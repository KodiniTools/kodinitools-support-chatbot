/**
 * Prüft Fakten der Wissensbasis gegen Repo-Dateien und öffentliche Seiten.
 * Jede Abweichung wird gemeldet, nie automatisch übernommen.
 */
import type { Fact, Manifest } from '../kb/schema.js';
import type { RepoReader } from './repo.js';

export type FactStatus = 'ok' | 'abweichung' | 'nicht_gefunden' | 'fehler';

export interface FactResult {
  fact: string;
  source: 'repo' | 'live';
  status: FactStatus;
  expected: string;
  actual?: string;
  detail?: string;
}

/** Erste Regex-Gruppe (oder ganzer Treffer) aus einem Text. Whitespace wird normalisiert. */
export function extract(text: string, pattern: string): string | null {
  const m = new RegExp(pattern, 'm').exec(text);
  if (!m) return null;
  return (m[1] ?? m[0]).replace(/\s+/g, ' ').trim();
}

export function compare(
  fact: string,
  source: FactResult['source'],
  expected: string,
  actual: string | null,
): FactResult {
  if (actual === null) return { fact, source, status: 'nicht_gefunden', expected };
  return { fact, source, status: actual === expected ? 'ok' : 'abweichung', expected, actual };
}

export async function checkRepoFacts(
  manifest: Manifest,
  reader: RepoReader,
): Promise<FactResult[]> {
  const results: FactResult[] = [];
  for (const tool of manifest.tools) {
    for (const f of tool.facts) {
      if (!f.repo_check) continue;
      try {
        const text = await reader.readText(f.repo_check.repo, f.repo_check.path);
        if (text === null) {
          results.push({
            fact: f.id,
            source: 'repo',
            status: 'nicht_gefunden',
            expected: f.expected,
            detail: 'Datei fehlt',
          });
          continue;
        }
        results.push(compare(f.id, 'repo', f.expected, extract(text, f.repo_check.pattern)));
      } catch (e) {
        results.push({
          fact: f.id,
          source: 'repo',
          status: 'fehler',
          expected: f.expected,
          detail: (e as Error).message,
        });
      }
    }
  }
  return results;
}

export type Fetcher = (
  url: string,
  signal: AbortSignal,
) => Promise<{ ok: boolean; status: number; text(): Promise<string> }>;

export interface LiveOptions {
  fetcher?: Fetcher;
  timeoutMs?: number;
  /** Pause zwischen zwei Abrufen derselben Seite wird durch Cache vermieden; zwischen Seiten optional. */
  delayMs?: number;
}

/**
 * Ruft öffentliche Seiten lesend ab (je URL einmal) und prüft die Live-Fakten.
 * Freigegeben von Kodini am 2026-11-28.
 */
export async function checkLiveFacts(
  manifest: Manifest,
  opts: LiveOptions = {},
): Promise<FactResult[]> {
  const fetcher: Fetcher =
    opts.fetcher ??
    ((url, signal) =>
      fetch(url, { signal, headers: { 'user-agent': 'kodinitools-kb-import/0.1' } }));
  const timeoutMs = opts.timeoutMs ?? 15_000;
  const cache = new Map<string, Promise<string>>();

  const load = (url: string): Promise<string> => {
    let p = cache.get(url);
    if (!p) {
      p = (async () => {
        if (opts.delayMs && cache.size > 0) await new Promise((r) => setTimeout(r, opts.delayMs));
        const ac = new AbortController();
        const timer = setTimeout(() => ac.abort(), timeoutMs);
        try {
          const res = await fetcher(url, ac.signal);
          if (!res.ok) throw new Error(`HTTP ${res.status}`);
          return htmlToText(await res.text());
        } finally {
          clearTimeout(timer);
        }
      })();
      cache.set(url, p);
    }
    return p;
  };

  const facts: Fact[] = manifest.tools.flatMap((t) => t.facts.filter((f) => f.live_check));
  const results: FactResult[] = [];
  for (const f of facts) {
    const lc = f.live_check;
    if (!lc) continue;
    try {
      results.push(compare(f.id, 'live', f.expected, extract(await load(lc.url), lc.pattern)));
    } catch (e) {
      const err = e as Error;
      const detail =
        err.name === 'AbortError' ? `Zeitüberschreitung nach ${timeoutMs} ms` : err.message;
      results.push({ fact: f.id, source: 'live', status: 'fehler', expected: f.expected, detail });
    }
  }
  return results;
}

/** Sehr einfache HTML-zu-Text-Umwandlung für Mustersuche (keine Ausführung, keine Skripte). */
export function htmlToText(html: string): string {
  return html
    .replace(/<script[\s\S]*?<\/script>/gi, ' ')
    .replace(/<style[\s\S]*?<\/style>/gi, ' ')
    .replace(/<[^>]+>/g, ' ')
    .replace(/&nbsp;/g, ' ')
    .replace(/&amp;/g, '&')
    .replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'")
    .replace(/\s+/g, ' ')
    .trim();
}
