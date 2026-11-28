/**
 * Modelladapter. Der Chat-Dienst kennt nur diese Schnittstelle; Tests verwenden ein Testmodell.
 */
import Anthropic from '@anthropic-ai/sdk';
import { MODELS, type ModelId } from './config.js';
import type { Usage } from './state.js';

export interface ModelRequest {
  model: ModelId;
  system: string;
  user: string;
  maxTokens: number;
  signal: AbortSignal;
}

export type StopKind = 'end' | 'max_tokens' | 'refusal' | 'other';

export interface ModelResult {
  stop: StopKind;
  usage: Usage;
}

export type ModelErrorCode = 'timeout' | 'aborted' | 'rate_limited' | 'overloaded' | 'auth' | 'api';

export class ModelError extends Error {
  constructor(
    readonly code: ModelErrorCode,
    message: string,
    /** Bereits angefallene Nutzung, falls bekannt. */
    readonly usage: Usage | null = null,
  ) {
    super(message);
    this.name = 'ModelError';
  }
}

export interface ModelAdapter {
  /** Streamt Text über `onText`; wirft ModelError. */
  stream(req: ModelRequest, onText: (delta: string) => void): Promise<ModelResult>;
}

function toUsage(u: Anthropic.Usage): Usage {
  return {
    input: u.input_tokens,
    output: u.output_tokens,
    cacheRead: u.cache_read_input_tokens ?? 0,
    cacheWrite: u.cache_creation_input_tokens ?? 0,
  };
}

function stopKind(s: Anthropic.StopReason | null): StopKind {
  switch (s) {
    case 'end_turn':
    case 'stop_sequence':
      return 'end';
    case 'max_tokens':
    case 'model_context_window_exceeded':
      return 'max_tokens';
    case 'refusal':
      return 'refusal';
    case 'tool_use':
    case 'pause_turn':
    case null:
      return 'other';
  }
}

export function mapError(e: unknown, signal: AbortSignal): ModelError {
  if (e instanceof ModelError) return e;
  if (signal.aborted) {
    const reason: unknown = signal.reason;
    return reason instanceof Error && reason.name === 'TimeoutError'
      ? new ModelError('timeout', 'Zeitlimit überschritten')
      : new ModelError('aborted', 'abgebrochen');
  }
  if (e instanceof Anthropic.APIConnectionTimeoutError) return new ModelError('timeout', e.message);
  if (e instanceof Anthropic.APIUserAbortError) return new ModelError('aborted', e.message);
  if (e instanceof Anthropic.RateLimitError) return new ModelError('rate_limited', e.message);
  if (e instanceof Anthropic.AuthenticationError || e instanceof Anthropic.PermissionDeniedError)
    return new ModelError('auth', e.message);
  if (e instanceof Anthropic.APIError && (e.status === 529 || e.status === 503))
    return new ModelError('overloaded', e.message);
  return new ModelError('api', e instanceof Error ? e.message : String(e));
}

export class AnthropicAdapter implements ModelAdapter {
  private readonly client: Anthropic;

  constructor(apiKey: string) {
    this.client = new Anthropic({ apiKey, maxRetries: 1 });
  }

  async stream(req: ModelRequest, onText: (delta: string) => void): Promise<ModelResult> {
    const effort = MODELS[req.model].effort;
    try {
      const stream = this.client.messages.stream(
        {
          model: req.model,
          max_tokens: req.maxTokens,
          system: [{ type: 'text', text: req.system, cache_control: { type: 'ephemeral' } }],
          messages: [{ role: 'user', content: req.user }],
          ...(effort ? { output_config: { effort } } : {}),
        },
        { signal: req.signal },
      );
      stream.on('text', (delta) => onText(delta));
      const msg = await stream.finalMessage();
      return { stop: stopKind(msg.stop_reason), usage: toUsage(msg.usage) };
    } catch (e) {
      throw mapError(e, req.signal);
    }
  }
}

/**
 * Ohne API-Schlüssel (lokale Vorschau): gibt die gefundenen Abschnitte unverändert wieder.
 * Kostet nichts und zeigt, welche Inhalte das Modell bekäme.
 */
export class ExtractiveAdapter implements ModelAdapter {
  stream(req: ModelRequest, onText: (delta: string) => void): Promise<ModelResult> {
    const blocks = [...req.user.matchAll(/<titel>([\s\S]*?)<\/titel>\n([\s\S]*?)\n<\/abschnitt>/g)]
      .slice(0, 2)
      .map((m) => `**${unescape(m[1] ?? '')}**\n${unescape(m[2] ?? '')}`);
    for (const part of blocks.join('\n\n').split(/(?<= )/)) onText(part);
    return Promise.resolve({
      stop: 'end',
      usage: { input: 0, output: 0, cacheRead: 0, cacheWrite: 0 },
    });
  }
}

function unescape(s: string): string {
  return s.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
}
