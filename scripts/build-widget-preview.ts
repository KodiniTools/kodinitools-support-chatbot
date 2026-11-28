/**
 * Erzeugt die interaktive Widget-Vorschau (eine HTML-Datei ohne Server).
 *
 *   tsx scripts/build-widget-preview.ts <bericht.md> [<bericht2.md> …] --out widget/preview/vorschau.html
 *
 * Die Antworttexte stammen aus Testläufen mit dem echten Modell (chat:eval). Sie laufen hier
 * erneut durch den Chat-Dienst mit einem Wiedergabe-Modell. Ereignisse, Tool-Angaben, Quellen
 * und Antwortprüfung entsprechen damit dem Server. Spätere Berichte überschreiben frühere.
 */
import { mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { parseArgs } from 'node:util';
import type { ModelAdapter } from '../src/chat/model.js';
import { ChatService, type ChatEvent } from '../src/chat/service.js';
import { StateStore } from '../src/chat/state.js';
import { exportSqlite } from '../src/export/sqlite.js';
import { loadKnowledgeBase } from '../src/kb/load.js';
import type { Lang } from '../src/kb/schema.js';
import { SearchQuestionsSchema } from '../src/search/eval.js';
import { KbIndex } from '../src/search/index.js';

interface Recorded {
  q: string;
  page?: string;
  text: string;
}

/** Liest die Antworttexte aus einem chat:eval-Bericht. */
function parseReport(md: string): Recorded[] {
  return md
    .split('\n## ')
    .slice(1)
    .map((block) => {
      const [q = '', ...rest] = block.split('\n');
      const body = rest.join('\n');
      const page = /Seite ([a-z0-9-]+)\)/.exec(body)?.[1];
      const text = body
        .replace(/^\s*Ergebnis:.*\n/, '')
        .replace(/^Quellen:.*\n/m, '')
        .split('\n---\n')[0]!
        .trim();
      return { q: q.trim(), ...(page ? { page } : {}), text };
    });
}

/** Spielt einen aufgezeichneten Text in Wortstücken ab. */
class ReplayModel implements ModelAdapter {
  constructor(private readonly text: string) {}
  stream(_req: unknown, onText: (d: string) => void) {
    for (const part of this.text.split(/(?<=\s)/)) onText(part);
    return Promise.resolve({
      stop: 'end' as const,
      usage: { input: 0, output: 0, cacheRead: 0, cacheWrite: 0 },
    });
  }
}

async function main(): Promise<void> {
  const { values, positionals } = parseArgs({
    allowPositionals: true,
    options: { out: { type: 'string', default: 'widget/preview/vorschau.html' } },
  });
  const recorded = new Map<string, Recorded>();
  for (const file of positionals) {
    for (const r of parseReport(await readFile(file, 'utf8'))) {
      // Antworten, die interne Begriffe nennen, nicht als Beispiel zeigen.
      if (/\bAbschnitt|Tool-Angabe/.test(r.text)) continue;
      recorded.set(`${r.q}|${r.page ?? ''}`, r);
    }
  }

  const kbDir = path.resolve('kb');
  const kb = await loadKnowledgeBase(kbDir);
  const questions = SearchQuestionsSchema.parse(
    JSON.parse(await readFile(path.join(kbDir, 'search-questions.json'), 'utf8')),
  ).questions;
  const dir = await mkdtemp(path.join(tmpdir(), 'widget-preview-'));
  const items: { q: string; lang: Lang; page: string | null; events: ChatEvent[] }[] = [];
  try {
    const file = path.join(dir, 'kb.sqlite');
    await exportSqlite(file, kb.manifest, kb.sections, { includeDrafts: true, version: 'vorschau' });
    const index = KbIndex.open(file);
    const state = await StateStore.open(null, 1000);
    for (const q of questions) {
      const rec = recorded.get(`${q.q}|${q.page ?? ''}`);
      const service = new ChatService({
        index,
        state,
        adapter: rec ? new ReplayModel(rec.text) : null,
        forbiddenTerms: kb.manifest.forbidden_terms,
      });
      const events: ChatEvent[] = [];
      const kind = await service.handle(
        { question: q.q, lang: q.lang, pageTool: q.page, history: [] },
        (e) => events.push(e),
        new AbortController().signal,
      );
      // Ohne Aufzeichnung gibt es nur Rückfrage und „kein Treffer“ (kein Modell nötig).
      if (kind === 'unavailable') continue;
      // Aufeinanderfolgende Textteile zusammenfassen; die Vorschau streamt sie selbst wortweise.
      const merged: ChatEvent[] = [];
      for (const e of events) {
        const last = merged.at(-1);
        if (e.type === 'delta' && last?.type === 'delta') last.text += e.text;
        else merged.push({ ...e });
      }
      items.push({ q: q.q, lang: q.lang, page: q.page ?? null, events: merged });
    }
    index.close();
  } finally {
    await rm(dir, { recursive: true, force: true });
  }

  const widget = await readFile('widget/kodini-chat.js', 'utf8');
  const template = await readFile('widget/preview/template.html', 'utf8');
  const html = template
    .replace('/*__WIDGET__*/', () => widget.replace(/<\/script/gi, '<\\/script'))
    .replace('/*__DATA__*/', () => `window.KC_PREVIEW = ${JSON.stringify({ items }).replace(/</g, '\\u003c')};`);
  await mkdir(path.dirname(values.out), { recursive: true });
  await writeFile(values.out, html);
  console.log(`${values.out}: ${items.length} Beispielfragen, ${Math.round(html.length / 1024)} KB`);
}

void main();
