/**
 * Testlauf mit echtem Modell: beantwortet die Testfragen (kb/search-questions.json) über den
 * vollständigen Chat-Ablauf und schreibt einen Bericht nach out/chat-eval-<datum>.md.
 *
 *   tsx src/cli/chat-eval.ts                 nur Kostenschätzung, kein Aufruf
 *   ANTHROPIC_API_KEY=… tsx src/cli/chat-eval.ts --yes [--limit 10] [--model claude-haiku-5-5]
 *
 * Kostet Geld: ohne --yes wird nichts gesendet. Die Wissensbasis wird samt Entwürfen exportiert.
 */
import { mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { parseArgs } from 'node:util';
import { DEFAULT_MODEL, MODEL_IDS, MODELS, type ModelId } from '../chat/config.js';
import { AnthropicAdapter } from '../chat/model.js';
import { SYSTEM_PROMPT } from '../chat/prompt.js';
import { ChatService, estimateCost, type ChatEvent } from '../chat/service.js';
import { StateStore } from '../chat/state.js';
import { exportSqlite } from '../export/sqlite.js';
import { loadKnowledgeBase } from '../kb/load.js';
import { SearchQuestionsSchema } from '../search/eval.js';
import { KbIndex } from '../search/index.js';

async function main(): Promise<number> {
  const { values } = parseArgs({
    options: {
      yes: { type: 'boolean', default: false },
      limit: { type: 'string' },
      model: { type: 'string' },
    },
  });
  const model = (values.model ?? DEFAULT_MODEL) as ModelId;
  if (!MODEL_IDS.includes(model)) {
    console.error(`Unbekanntes Modell. Erlaubt: ${MODEL_IDS.join(', ')}`);
    return 1;
  }
  const kbDir = path.resolve(process.env.KB_DIR ?? 'kb');
  const kb = await loadKnowledgeBase(kbDir);
  const all = SearchQuestionsSchema.parse(
    JSON.parse(await readFile(path.join(kbDir, 'search-questions.json'), 'utf8')),
  ).questions;
  const questions = all.slice(0, values.limit ? Number(values.limit) : all.length);

  // Grobe Obergrenze: je Frage ca. 6000 Zeichen Eingabe und volle Ausgabelänge.
  const perQuestion = estimateCost(model, SYSTEM_PROMPT.length, 6000);
  const total = perQuestion * questions.length;
  console.log(
    `${questions.length} Fragen mit ${MODELS[model].label}: höchstens ca. ${total.toFixed(2)} $ (meist deutlich weniger).`,
  );
  if (!values.yes) {
    console.log('Nichts gesendet. Mit --yes ausführen, um die Fragen wirklich zu stellen.');
    return 0;
  }
  const apiKey = process.env.ANTHROPIC_API_KEY;
  if (!apiKey) {
    console.error('ANTHROPIC_API_KEY fehlt.');
    return 1;
  }

  const dir = await mkdtemp(path.join(tmpdir(), 'chat-eval-'));
  try {
    const file = path.join(dir, 'kb.sqlite');
    await exportSqlite(file, kb.manifest, kb.sections, { includeDrafts: true, version: 'eval' });
    const index = KbIndex.open(file);
    const state = await StateStore.open(null, 1000);
    state.setSettings({ model });
    const service = new ChatService({
      index,
      state,
      adapter: new AnthropicAdapter(apiKey),
      forbiddenTerms: kb.manifest.forbidden_terms,
    });
    const lines = [
      `# Chat-Testlauf ${new Date().toISOString().slice(0, 10)}`,
      '',
      `Modell: ${MODELS[model].label}`,
      '',
    ];
    for (const q of questions) {
      let text = '';
      let sources: string[] = [];
      const emit = (e: ChatEvent): void => {
        if (e.type === 'delta') text += e.text;
        if (e.type === 'replace') text = e.text;
        if (e.type === 'meta') sources = e.sources.map((s) => s.url);
      };
      const started = Date.now();
      const kind = await service.handle(
        { question: q.q, lang: q.lang, pageTool: q.page, history: [] },
        emit,
        new AbortController().signal,
      );
      const ms = Date.now() - started;
      console.log(`${kind.padEnd(11)} ${String(ms).padStart(6)} ms  ${q.q}`);
      lines.push(
        `## ${q.q}`,
        '',
        `Ergebnis: ${kind} (erwartet ${q.expect}${q.page ? `, Seite ${q.page}` : ''}), ${ms} ms`,
        sources.length ? `Quellen: ${sources.join(', ')}` : '',
        '',
        text,
        '',
      );
    }
    const m = state.month();
    lines.push(
      '---',
      '',
      `Kosten: ${m.cost_usd.toFixed(4)} $, Tokens ${m.tokens.input} ein / ${m.tokens.output} aus`,
    );
    await mkdir('out', { recursive: true });
    const report = path.join('out', `chat-eval-${new Date().toISOString().slice(0, 10)}.md`);
    await writeFile(report, lines.join('\n'));
    index.close();
    console.log(`Bericht: ${report} (Kosten ${m.cost_usd.toFixed(4)} $)`);
    return 0;
  } finally {
    await rm(dir, { recursive: true, force: true });
  }
}

main().then(
  (code) => process.exit(code),
  (e: unknown) => {
    console.error((e as Error).message);
    process.exit(1);
  },
);
