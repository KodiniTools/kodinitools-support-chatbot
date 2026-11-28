/**
 * Ablauf einer Chatfrage: Suche → (Rückfrage | kein Treffer | Budget erschöpft | Modellantwort).
 * Ohne passenden Abschnitt wird das Modell nie aufgerufen.
 */
import type { Lang } from '../kb/schema.js';
import { HOME_TOOL, type KbIndex, type ToolInfo } from '../search/index.js';
import { LIMITS, MODELS, type ModelId } from './config.js';
import { AnswerGuard, urlKey } from './guard.js';
import { detectLang } from './lang.js';
import { texts, type Links } from './messages.js';
import type { MissLog } from './misses.js';
import { mapError, ModelError, type ModelAdapter } from './model.js';
import { buildUserMessage, SYSTEM_PROMPT, type HistoryTurn } from './prompt.js';
import type { StateStore, Usage } from './state.js';

export interface ChatRequest {
  question: string;
  lang?: Lang | undefined;
  pageTool?: string | undefined;
  history: HistoryTurn[];
}

export type ResultKind = 'answer' | 'clarify' | 'none' | 'unavailable' | 'error' | 'blocked';

export interface PublicTool {
  name: string;
  url: string;
  processing: ToolInfo['processing'];
}

export type ChatEvent =
  | {
      type: 'meta';
      kind: ResultKind;
      lang: Lang;
      tools: PublicTool[];
      sources: { title: string; url: string }[];
    }
  | { type: 'delta'; text: string }
  | { type: 'replace'; text: string }
  | { type: 'done'; kind: ResultKind };

export interface ChatServiceDeps {
  index: KbIndex;
  state: StateStore;
  /** null = kein Modell verfügbar (z. B. kein API-Schlüssel). */
  adapter: ModelAdapter | null;
  forbiddenTerms: readonly string[];
  /** Optional: protokolliert Fragen ohne Treffer für die Pflege der Wissensbasis. */
  misses?: MissLog | undefined;
}

/** Grobe Kostenschätzung vor dem Aufruf: ca. 3,5 Zeichen je Token, volle Ausgabelänge. */
export function estimateCost(model: ModelId, systemChars: number, userChars: number): number {
  const p = MODELS[model];
  const input = (systemChars + userChars) / 3.5;
  return (input * p.input + LIMITS.maxOutputTokens * p.output) / 1_000_000;
}

const ZERO_USAGE: Usage = { input: 0, output: 0, cacheRead: 0, cacheWrite: 0 };
const NO_COST_ERRORS = new Set<string>(['auth', 'rate_limited', 'overloaded']);

const publicTool = (t: ToolInfo): PublicTool => ({
  name: t.name,
  url: t.url,
  processing: t.processing,
});

export class ChatService {
  constructor(private readonly deps: ChatServiceDeps) {}

  private links(lang: Lang): Links {
    return {
      overview: this.deps.index.metaValue(`overview_url_${lang}`) ?? 'https://kodinitools.com/',
      contact:
        this.deps.index.metaValue(`contact_url_${lang}`) ??
        'https://kodinitools.com/kontaktformular/',
    };
  }

  /**
   * Tool aus dem Gesprächsverlauf: Nennt die neue Frage kein Tool, gilt das zuletzt genannte
   * als Seitenhinweis („Und wie lange dauert das?“).
   */
  private contextTool(req: ChatRequest): string | undefined {
    const page = this.deps.index.resolvePageTool(req.pageTool);
    if (this.deps.index.detectTools(req.question).length) return page;
    for (const turn of [...req.history].reverse()) {
      const t = this.deps.index.detectTools(turn.q).find((x) => x !== HOME_TOOL);
      if (t) return t;
    }
    return page;
  }

  async handle(
    req: ChatRequest,
    emit: (e: ChatEvent) => void,
    signal: AbortSignal,
  ): Promise<ResultKind> {
    const { state, index } = this.deps;
    const lang = detectLang(req.question, req.lang);
    const t = texts(lang);
    const links = this.links(lang);
    const result = index.search(req.question, { lang, pageTool: this.contextTool(req) });

    const finish = (
      kind: ResultKind,
      text: string,
      tool: string | null,
      tools: PublicTool[] = [],
    ): ResultKind => {
      emit({ type: 'meta', kind, lang, tools, sources: [] });
      emit({ type: 'delta', text });
      emit({ type: 'done', kind });
      state.count(kind, tool);
      return kind;
    };

    if (result.kind === 'clarify') {
      return finish(
        'clarify',
        t.clarify(result.candidates.map((c) => `[${c.name}](${c.url})`)),
        null,
        result.candidates.map(publicTool),
      );
    }
    if (result.kind === 'none') {
      this.deps.misses?.add({
        q: req.question,
        lang,
        page: index.resolvePageTool(req.pageTool) ?? null,
      });
      return finish('none', t.none(links), null);
    }

    const tool = result.tools[0]?.tool_id ?? null;
    const adapter = this.deps.adapter;
    const model = state.model;
    const user = buildUserMessage({
      lang,
      links,
      tools: result.tools,
      hits: result.hits,
      history: req.history,
      question: req.question,
      historyTurns: LIMITS.historyTurns,
      historyAnswerChars: LIMITS.historyAnswerChars,
    });
    const estimate = estimateCost(model, SYSTEM_PROMPT.length, user.length);
    if (!adapter || !state.reserve(estimate)) {
      return finish('unavailable', t.unavailable(links), tool);
    }

    const seen = new Set<string>();
    const sources = result.hits
      .filter((h) => !seen.has(h.public_url) && seen.add(h.public_url))
      .map((h) => ({ title: h.title, url: h.public_url }));
    emit({ type: 'meta', kind: 'answer', lang, tools: result.tools.map(publicTool), sources });

    const known = new Set(
      [
        links.overview,
        links.contact,
        ...result.tools.map((x) => x.url),
        ...result.hits.map((h) => h.public_url),
      ]
        .map(urlKey)
        .filter((k): k is string => k !== null),
    );
    const guard = new AnswerGuard(this.deps.forbiddenTerms, known);
    // Bricht das Modell ab, sobald die Prüfung anschlägt: Der Rest würde nur Kosten verursachen.
    const stop = new AbortController();
    const ctrl = AbortSignal.any([signal, stop.signal, AbortSignal.timeout(LIMITS.modelTimeoutMs)]);
    const blocked = (reason: string): ResultKind => {
      emit({ type: 'replace', text: t.blocked(links) });
      emit({ type: 'done', kind: 'blocked' });
      state.count('blocked', tool, reason);
      return 'blocked';
    };
    let usage: Usage | null = null;
    try {
      const res = await adapter.stream(
        { model, system: SYSTEM_PROMPT, user, maxTokens: LIMITS.maxOutputTokens, signal: ctrl },
        (delta) => {
          const out = guard.push(delta);
          if (out) emit({ type: 'delta', text: out });
          if (guard.blocked) stop.abort();
        },
      );
      usage = res.usage;
      const rest = guard.end();
      if (rest) emit({ type: 'delta', text: rest });
      if (guard.blocked) return blocked('guard');
      if (res.stop === 'refusal') return blocked('refusal');
      if (!guard.text.trim()) throw new ModelError('api', 'leere Antwort');
      emit({ type: 'done', kind: 'answer' });
      state.count('answer', tool, res.stop === 'max_tokens' ? 'max_tokens' : undefined);
      return 'answer';
    } catch (e) {
      if (guard.blocked) return blocked('guard');
      const err = mapError(e, ctrl);
      // Abgelehnte Anfragen (Zugang, Last) kosten nichts; sonst bucht settle() die Schätzung.
      usage ??= err.usage ?? (NO_COST_ERRORS.has(err.code) ? ZERO_USAGE : null);
      if (err.code !== 'aborted') {
        emit({ type: 'replace', text: t.failed(links) });
        emit({ type: 'done', kind: 'error' });
        console.error(`Modellfehler (${err.code}): ${err.message}`);
      }
      state.count('error', tool, err.code);
      return 'error';
    } finally {
      state.settle(estimate, model, usage);
    }
  }
}
