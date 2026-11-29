/**
 * HTTP-Schnittstelle (node:http, ohne Framework). Läuft nur auf 127.0.0.1 hinter NGINX.
 *
 *   POST {base}/chat            Frage stellen, Antwort als Server-Sent Events
 *   GET  {base}/health          Lebenszeichen
 *   GET  {base}/admin           Verwaltungsseite (Basic Auth)
 *   POST {base}/admin/settings  Modell und Budget speichern (Basic Auth + X-Requested-With)
 *   POST {base}/admin/misses/clear  Protokoll der Fragen ohne Treffer leeren (wie settings)
 */
import { randomBytes } from 'node:crypto';
import { createServer, type IncomingMessage, type Server, type ServerResponse } from 'node:http';
import { z } from 'zod';
import { LANGS } from '../kb/schema.js';
import { checkBasicAuth, renderAdmin } from './admin.js';
import { LIMITS, MODEL_IDS, type ChatConfig } from './config.js';
import { texts } from './messages.js';
import type { MissLog } from './misses.js';
import type { KbStats } from '../search/index.js';
import { RateLimiter } from './ratelimit.js';
import type { ChatEvent, ChatService } from './service.js';
import { monthKey, type StateStore } from './state.js';

export const ChatBodySchema = z
  .object({
    question: z.string().trim().min(1).max(LIMITS.questionChars),
    lang: z.enum(LANGS).optional(),
    page_tool: z
      .string()
      .regex(/^[a-z0-9_-]{1,40}$/)
      .optional(),
    history: z
      .array(
        z.object({
          q: z.string().max(LIMITS.questionChars),
          a: z.string().max(4000),
        }),
      )
      .max(10)
      .default([]),
  })
  .strict();

const SettingsSchema = z
  .object({
    model: z.enum(MODEL_IDS).optional(),
    budget_usd: z.number().min(1).max(1000).optional(),
  })
  .strict();

export interface HttpDeps {
  config: Pick<ChatConfig, 'basePath' | 'adminPasswordHash' | 'trustProxy' | 'allowedOrigins'>;
  service: ChatService;
  state: StateStore;
  misses?: MissLog | undefined;
  kbVersion: string;
  /** Umfang der geladenen Wissensbasis; fehlt er, zeigt die Verwaltungsseite nur die Version. */
  kbStats?: KbStats | undefined;
  modelAvailable: boolean;
  limiter?: RateLimiter;
  now?: () => number;
}

class HttpError extends Error {
  constructor(
    readonly status: number,
    message: string,
  ) {
    super(message);
  }
}

const BASE_HEADERS = {
  'x-content-type-options': 'nosniff',
  'referrer-policy': 'no-referrer',
  'cache-control': 'no-store',
};

function sendJson(
  res: ServerResponse,
  status: number,
  body: unknown,
  extra: Record<string, string> = {},
): void {
  res.writeHead(status, {
    ...BASE_HEADERS,
    'content-type': 'application/json; charset=utf-8',
    ...extra,
  });
  res.end(JSON.stringify(body));
}

async function readBody(req: IncomingMessage, max: number): Promise<unknown> {
  const type = req.headers['content-type'] ?? '';
  if (!type.toLowerCase().startsWith('application/json')) throw new HttpError(415, 'JSON erwartet');
  const chunks: Buffer[] = [];
  let size = 0;
  for await (const chunk of req as AsyncIterable<Buffer>) {
    size += chunk.length;
    if (size > max) throw new HttpError(413, 'Anfrage zu groß');
    chunks.push(chunk);
  }
  try {
    return JSON.parse(Buffer.concat(chunks).toString('utf8')) as unknown;
  } catch {
    throw new HttpError(400, 'ungültiges JSON');
  }
}

export function createChatServer(deps: HttpDeps): Server {
  const { config, service, state } = deps;
  const base = config.basePath;
  const limiter = deps.limiter ?? new RateLimiter(LIMITS.perMinute, LIMITS.perDay);
  const now = deps.now ?? (() => Date.now());
  const adminFailures = new Map<string, number[]>();

  const clientIp = (req: IncomingMessage): string => {
    if (config.trustProxy) {
      const xff = req.headers['x-forwarded-for'];
      const list = (Array.isArray(xff) ? xff.join(',') : (xff ?? ''))
        .split(',')
        .map((s) => s.trim());
      const last = list.filter(Boolean).at(-1);
      if (last) return last;
    }
    return req.socket.remoteAddress ?? 'unbekannt';
  };

  const corsHeaders = (req: IncomingMessage): Record<string, string> => {
    const origin = req.headers.origin;
    if (!origin) return {};
    if (!config.allowedOrigins.includes(origin)) throw new HttpError(403, 'Origin nicht erlaubt');
    return { 'access-control-allow-origin': origin, vary: 'Origin' };
  };

  async function chat(req: IncomingMessage, res: ServerResponse): Promise<void> {
    const cors = corsHeaders(req);
    const parsed = ChatBodySchema.safeParse(await readBody(req, LIMITS.bodyBytes));
    if (!parsed.success) {
      sendJson(res, 400, { error: 'invalid', message: texts('de').invalid }, cors);
      return;
    }
    const body = parsed.data;
    const key = limiter.key(clientIp(req));
    const take = limiter.take(key);
    if (!take.ok) {
      state.count('limited', null);
      const lang = body.lang ?? 'de';
      sendJson(
        res,
        429,
        { error: 'rate_limited', message: texts(lang).rateLimited },
        {
          ...cors,
          'retry-after': String(take.retryAfterS),
        },
      );
      return;
    }

    res.writeHead(200, {
      ...BASE_HEADERS,
      ...cors,
      'content-type': 'text/event-stream; charset=utf-8',
      connection: 'keep-alive',
      'x-accel-buffering': 'no',
    });
    const ctrl = new AbortController();
    res.on('close', () => {
      if (!res.writableFinished) ctrl.abort();
    });
    const emit = (e: ChatEvent): void => {
      if (!res.writableEnded) res.write(`event: ${e.type}\ndata: ${JSON.stringify(e)}\n\n`);
    };
    try {
      await service.handle(
        {
          question: body.question,
          lang: body.lang,
          pageTool: body.page_tool,
          history: body.history,
        },
        emit,
        ctrl.signal,
      );
    } catch (e) {
      console.error('Chatfehler:', (e as Error).message);
      const t = texts(body.lang ?? 'de');
      emit({
        type: 'replace',
        text: t.failed({ overview: '', contact: 'https://kodinitools.com/kontaktformular/' }),
      });
      emit({ type: 'done', kind: 'error' });
    }
    res.end();
  }

  /** Basic Auth mit Sperre nach wiederholten Fehlversuchen je Adresse. */
  function adminAuth(req: IncomingMessage, res: ServerResponse): boolean {
    const hash = config.adminPasswordHash;
    if (!hash) {
      sendJson(res, 404, { error: 'not_found' });
      return false;
    }
    const key = limiter.key(clientIp(req));
    const t = now();
    const fails = (adminFailures.get(key) ?? []).filter((x) => t - x < LIMITS.adminWindowMs);
    if (fails.length >= LIMITS.adminFailures) {
      sendJson(
        res,
        429,
        { error: 'locked' },
        { 'retry-after': String(LIMITS.adminWindowMs / 1000) },
      );
      return false;
    }
    if (checkBasicAuth(req.headers.authorization, hash)) {
      adminFailures.delete(key);
      return true;
    }
    if (req.headers.authorization) adminFailures.set(key, [...fails, t]);
    res.writeHead(401, {
      ...BASE_HEADERS,
      'www-authenticate': 'Basic realm="Chat-Verwaltung", charset="UTF-8"',
      'content-type': 'text/plain; charset=utf-8',
    });
    res.end('Anmeldung erforderlich');
    return false;
  }

  function adminPage(req: IncomingMessage, res: ServerResponse): void {
    if (!adminAuth(req, res)) return;
    const nonce = randomBytes(16).toString('base64');
    const html = renderAdmin(
      {
        model: state.model,
        budgetUsd: state.budgetUsd,
        month: monthKey(new Date(now())),
        stats: state.month(monthKey(new Date(now()))),
        kbVersion: deps.kbVersion,
        kbStats: deps.kbStats ?? null,
        modelAvailable: deps.modelAvailable,
        basePath: base,
        misses: deps.misses?.enabled
          ? { days: deps.misses.days, entries: deps.misses.list() }
          : null,
      },
      nonce,
    );
    res.writeHead(200, {
      ...BASE_HEADERS,
      'content-type': 'text/html; charset=utf-8',
      'content-security-policy': `default-src 'none'; script-src 'nonce-${nonce}'; style-src 'nonce-${nonce}'; connect-src 'self'; form-action 'none'; frame-ancestors 'none'; base-uri 'none'`,
      'x-frame-options': 'DENY',
    });
    res.end(html);
  }

  /** Schutz gegen Formular-CSRF: einfache Formulare können diesen Header nicht setzen. */
  function checkAdminWrite(req: IncomingMessage): void {
    if (req.headers['x-requested-with'] !== 'fetch') throw new HttpError(403, 'Header fehlt');
    if (req.headers.origin && !config.allowedOrigins.includes(req.headers.origin))
      throw new HttpError(403, 'Origin nicht erlaubt');
  }

  function adminClearMisses(req: IncomingMessage, res: ServerResponse): void {
    if (!adminAuth(req, res)) return;
    checkAdminWrite(req);
    deps.misses?.clear();
    sendJson(res, 200, { cleared: true });
  }

  async function adminSettings(req: IncomingMessage, res: ServerResponse): Promise<void> {
    if (!adminAuth(req, res)) return;
    checkAdminWrite(req);
    const parsed = SettingsSchema.safeParse(await readBody(req, 1024));
    if (!parsed.success) throw new HttpError(400, 'ungültige Einstellungen');
    const s = parsed.data;
    state.setSettings({
      ...(s.model ? { model: s.model } : {}),
      ...(s.budget_usd !== undefined ? { budget_usd: s.budget_usd } : {}),
    });
    sendJson(res, 200, { model: state.model, budget_usd: state.budgetUsd });
  }

  return createServer((req, res) => {
    const url = new URL(req.url ?? '/', 'http://localhost');
    // Ein Schrägstrich am Ende zählt nicht („/admin/“ wie „/admin“).
    const pathname = url.pathname.length > 1 ? url.pathname.replace(/\/+$/, '') : url.pathname;
    const route = `${req.method ?? 'GET'} ${pathname}`;
    const handle = async (): Promise<void> => {
      switch (route) {
        case `POST ${base}/chat`:
          return chat(req, res);
        case `OPTIONS ${base}/chat`: {
          const cors = corsHeaders(req);
          res.writeHead(204, {
            ...BASE_HEADERS,
            ...cors,
            'access-control-allow-methods': 'POST',
            'access-control-allow-headers': 'content-type',
            'access-control-max-age': '600',
          });
          res.end();
          return;
        }
        case `GET ${base}/health`:
          return sendJson(res, 200, { ok: true, kb: deps.kbVersion });
        case `GET ${base}/admin`:
          return adminPage(req, res);
        case `POST ${base}/admin/settings`:
          return adminSettings(req, res);
        case `POST ${base}/admin/misses/clear`:
          return adminClearMisses(req, res);
        default:
          return sendJson(res, 404, { error: 'not_found' });
      }
    };
    handle().catch((e: unknown) => {
      const status = e instanceof HttpError ? e.status : 500;
      if (status === 500) console.error('Serverfehler:', (e as Error).message);
      if (!res.headersSent)
        sendJson(res, status, { error: e instanceof HttpError ? e.message : 'Serverfehler' });
      else res.end();
    });
  });
}
