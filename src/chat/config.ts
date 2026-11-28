/**
 * Konfiguration des Chat-Servers aus Umgebungsvariablen.
 * Der API-Schlüssel kommt nur aus der Umgebung und wird nie protokolliert oder ausgeliefert.
 */
import { z } from 'zod';

/** Preise in US-Dollar je Million Tokens (Stand 2026-11, Anthropic-Preisliste). */
export const MODELS = {
  'claude-opus-5-5': {
    label: 'Claude Opus 5.5',
    input: 4,
    output: 20,
    cacheRead: 0.2,
    cacheWrite: 5,
    effort: 'low',
  },
  'claude-sonnet-5-5': {
    label: 'Claude Sonnet 5.5',
    input: 2,
    output: 10,
    cacheRead: 0.1,
    cacheWrite: 2.5,
    effort: 'low',
  },
  // Annahme: Haiku ohne effort-Parameter; Cache-Lesepreis als 10 % des Eingabepreises angesetzt.
  'claude-haiku-5-5': {
    label: 'Claude Haiku 5.5',
    input: 0.1,
    output: 0.5,
    cacheRead: 0.01,
    cacheWrite: 0.125,
    effort: null,
  },
} as const satisfies Record<
  string,
  {
    label: string;
    input: number;
    output: number;
    cacheRead: number;
    cacheWrite: number;
    effort: 'low' | null;
  }
>;
export type ModelId = keyof typeof MODELS;
export const MODEL_IDS = Object.keys(MODELS) as [ModelId, ...ModelId[]];
/** Kodini 2026-11-28: Sonnet als Standard (Modelltest); Opus und Haiku auf der Admin-Seite wählbar. */
export const DEFAULT_MODEL: ModelId = 'claude-sonnet-5-5';

const bool = z
  .enum(['true', 'false', '1', '0'])
  .optional()
  .transform((v) => v === 'true' || v === '1');

const EnvSchema = z.object({
  ANTHROPIC_API_KEY: z.string().min(1).optional(),
  KB_FILE: z.string().default('out/kb.sqlite'),
  STATE_FILE: z.string().default('out/chat-state.json'),
  /** Protokoll der Fragen ohne Treffer (nur Text, Sprache, Tool-Seite, Zeit). */
  MISS_LOG_FILE: z.string().default('out/chat-misses.json'),
  /** Aufbewahrung in Tagen; 0 schaltet das Protokoll ab und leert die Datei. */
  MISS_LOG_DAYS: z.coerce.number().int().min(0).max(90).default(30),
  HOST: z.string().default('127.0.0.1'),
  PORT: z.coerce.number().int().min(1).max(65535).default(8787),
  BASE_PATH: z
    .string()
    .regex(/^\/[a-z0-9-]+$/)
    .default('/chat-api'),
  /** Format: scrypt$<salt base64>$<hash base64> (erzeugt mit npm run chat:admin-hash). */
  ADMIN_PASSWORD_HASH: z
    .string()
    .regex(/^scrypt\$[A-Za-z0-9+/=]+\$[A-Za-z0-9+/=]+$/)
    .optional(),
  MONTHLY_BUDGET_USD: z.coerce.number().positive().max(1000).default(25),
  /** Nur hinter NGINX auf true setzen: dann zählt die letzte Adresse aus X-Forwarded-For. */
  TRUST_PROXY: bool,
  /** Kommagetrennt; Anfragen mit anderem Origin-Header werden abgelehnt. */
  ALLOWED_ORIGINS: z.string().default('https://kodinitools.com,https://www.kodinitools.com'),
});

export interface ChatConfig {
  apiKey: string | undefined;
  kbFile: string;
  stateFile: string;
  missLogFile: string;
  missLogDays: number;
  host: string;
  port: number;
  basePath: string;
  adminPasswordHash: string | undefined;
  defaultBudgetUsd: number;
  trustProxy: boolean;
  allowedOrigins: string[];
}

export function loadConfig(env: NodeJS.ProcessEnv = process.env): ChatConfig {
  // Leere Werte (z. B. aus .env.example übernommen) gelten als nicht gesetzt.
  const e = EnvSchema.parse(
    Object.fromEntries(Object.entries(env).filter(([, v]) => v !== undefined && v !== '')),
  );
  return {
    apiKey: e.ANTHROPIC_API_KEY,
    kbFile: e.KB_FILE,
    stateFile: e.STATE_FILE,
    missLogFile: e.MISS_LOG_FILE,
    missLogDays: e.MISS_LOG_DAYS,
    host: e.HOST,
    port: e.PORT,
    basePath: e.BASE_PATH,
    adminPasswordHash: e.ADMIN_PASSWORD_HASH,
    defaultBudgetUsd: e.MONTHLY_BUDGET_USD,
    trustProxy: e.TRUST_PROXY,
    allowedOrigins: e.ALLOWED_ORIGINS.split(',')
      .map((o) => o.trim())
      .filter(Boolean),
  };
}

/** Feste Grenzen (Architekturdokument, Etappe 3). */
export const LIMITS = {
  questionChars: 500,
  historyTurns: 3,
  historyAnswerChars: 1200,
  bodyBytes: 16 * 1024,
  perMinute: 10,
  perDay: 60,
  modelTimeoutMs: 20_000,
  /** Inklusive Denkanteil; die sichtbare Antwort soll rund 800 Tokens nicht überschreiten. */
  maxOutputTokens: 2048,
  adminFailures: 5,
  adminWindowMs: 15 * 60_000,
} as const;
