/**
 * Kommandozeile der Wissensbasis.
 *
 *   tsx src/cli/kb.ts validate
 *   tsx src/cli/kb.ts check   [--repos <dir>] [--live] [--mark] [--save-state]
 *   tsx src/cli/kb.ts approve <abschnitt-id | tool_id> [--by <name>]
 *   tsx src/cli/kb.ts export  [--out <datei>] [--include-drafts]
 *   tsx src/cli/kb.ts import-texts [--repos <dir>]
 *   tsx src/cli/kb.ts search "<frage>" [--lang de|en] [--page <tool_id>] [--db <kb.sqlite>]
 *   tsx src/cli/kb.ts search-eval  (Testfragen aus kb/search-questions.json, inkl. Entwürfe)
 *
 * Umgebungsvariablen: KB_DIR (Standard ./kb), REPOS_DIR (Standard ../repos)
 */
import { mkdir, mkdtemp, readFile, rm, unlink, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { parseArgs } from 'node:util';
import { exportSqlite } from '../export/sqlite.js';
import { readState, snapshot, writeState } from '../import/changes.js';
import { checkLiveFacts, checkRepoFacts, type FactResult } from '../import/facts.js';
import { localRepoReader } from '../import/repo.js';
import { affectedSections, renderReport } from '../import/report.js';
import { importTexts, renderImportReport, TextSourcesSchema } from '../import/texts.js';
import { contentHash, loadKnowledgeBase, type KnowledgeBase } from '../kb/load.js';
import { checkKnowledgeBase } from '../kb/rules.js';
import { LANGS, type Lang } from '../kb/schema.js';
import { describeResult, runSearchEval, SearchQuestionsSchema } from '../search/eval.js';
import { KbIndex } from '../search/index.js';

const KB_DIR = path.resolve(process.env.KB_DIR ?? 'kb');
const today = (): string => new Date().toISOString().slice(0, 10);

/** Öffnet die angegebene kb.sqlite oder exportiert die Wissensbasis samt Entwürfen in eine temporäre Datei. */
async function withIndex<T>(
  kb: KnowledgeBase,
  db: string | undefined,
  fn: (index: KbIndex) => T,
): Promise<T> {
  if (db) {
    const index = KbIndex.open(path.resolve(db));
    try {
      return fn(index);
    } finally {
      index.close();
    }
  }
  const dir = await mkdtemp(path.join(tmpdir(), 'kb-search-'));
  try {
    const file = path.join(dir, 'kb.sqlite');
    await exportSqlite(file, kb.manifest, kb.sections, { includeDrafts: true, version: 'search' });
    const index = KbIndex.open(file);
    try {
      return fn(index);
    } finally {
      index.close();
    }
  } finally {
    await rm(dir, { recursive: true, force: true });
  }
}

async function main(argv: string[]): Promise<number> {
  const [cmd, ...rest] = argv;
  const { values, positionals } = parseArgs({
    args: rest,
    allowPositionals: true,
    options: {
      repos: { type: 'string' },
      live: { type: 'boolean', default: false },
      mark: { type: 'boolean', default: false },
      'save-state': { type: 'boolean', default: false },
      by: { type: 'string', default: 'kodini' },
      out: { type: 'string' },
      'include-drafts': { type: 'boolean', default: false },
      lang: { type: 'string', default: 'de' },
      page: { type: 'string' },
      db: { type: 'string' },
    },
  });

  const kb = await loadKnowledgeBase(KB_DIR);
  const findings = checkKnowledgeBase(kb.manifest, kb.sections);
  const errors = findings.filter((f) => f.severity === 'fehler');

  switch (cmd) {
    case 'validate': {
      for (const f of findings)
        console.log(`${f.severity.toUpperCase()} ${f.section ?? f.tool ?? ''}: ${f.message}`);
      console.log(
        `${kb.sections.length} Abschnitte, ${errors.length} Fehler, ${findings.length - errors.length} Warnungen`,
      );
      return errors.length ? 1 : 0;
    }

    case 'check': {
      const reader = localRepoReader(
        path.resolve(values.repos ?? process.env.REPOS_DIR ?? '../repos'),
      );
      const stateFile = path.join(KB_DIR, '.state', 'import-state.json');
      const prev = await readState(stateFile);
      const snap = await snapshot(kb.manifest, reader);
      const changes = snap.changesFor(prev);
      const facts: FactResult[] = await checkRepoFacts(kb.manifest, reader);
      if (values.live) facts.push(...(await checkLiveFacts(kb.manifest, { delayMs: 500 })));

      const report = renderReport({
        date: today(),
        findings,
        changes,
        facts,
        sections: kb.sections,
        liveChecked: values.live,
      });
      await mkdir('out', { recursive: true });
      const reportFile = path.join('out', `pruefbericht-${today()}.md`);
      await writeFile(reportFile, report, 'utf8');
      console.log(`Bericht: ${reportFile}`);

      if (values.mark) {
        // Nur echte Faktenabweichungen sperren den Abschnitt; reine Dateiänderungen werden nur gemeldet.
        const factOnly = affectedSections(
          kb.sections,
          [],
          facts.filter((f) => f.status === 'abweichung'),
        );
        const ids = new Set(factOnly.map((a) => a.id));
        for (const f of kb.files) {
          let dirty = false;
          for (const s of f.data.sections) {
            if (ids.has(s.id) && s.status !== 'zu_pruefen') {
              s.status = 'zu_pruefen';
              dirty = true;
            }
          }
          if (dirty) await writeFile(f.file, JSON.stringify(f.data, null, 2) + '\n', 'utf8');
        }
        console.log(`${ids.size} Abschnitte als „zu prüfen“ markiert`);
      }
      if (values['save-state']) {
        await writeState(stateFile, snap.state);
        console.log('Importstand gespeichert');
      }
      return facts.some((f) => f.status === 'abweichung') ? 2 : 0;
    }

    case 'approve': {
      if (errors.length) {
        console.error('Freigabe abgelehnt: Die Wissensbasis hat Regelfehler (kb:validate).');
        return 1;
      }
      const target = positionals[0];
      if (!target) {
        console.error('Bitte Abschnitts-ID oder tool_id angeben.');
        return 1;
      }
      let n = 0;
      let held = 0;
      for (const f of kb.files) {
        let dirty = false;
        for (const s of f.data.sections) {
          if (s.id !== target && s.tool_id !== target) continue;
          // Abschnitte mit Prüfhinweis nur einzeln (per ID) freigeben
          if (s.id !== target && s.review_note) {
            held++;
            continue;
          }
          s.status = 'freigegeben';
          s.approved = { hash: contentHash(s), date: today(), by: values.by ?? 'kodini' };
          dirty = true;
          n++;
        }
        if (dirty) await writeFile(f.file, JSON.stringify(f.data, null, 2) + '\n', 'utf8');
      }
      console.log(`${n} Abschnitte freigegeben`);
      if (held)
        console.log(
          `${held} Abschnitte mit Prüfhinweis übersprungen (bitte prüfen und einzeln per ID freigeben)`,
        );
      return n ? 0 : 1;
    }

    case 'export': {
      if (errors.length) {
        console.error('Export abgelehnt: Die Wissensbasis hat Regelfehler (kb:validate).');
        return 1;
      }
      const out = path.resolve(values.out ?? 'out/kb.sqlite');
      await mkdir(path.dirname(out), { recursive: true });
      const res = await exportSqlite(out, kb.manifest, kb.sections, {
        includeDrafts: values['include-drafts'],
        version: today(),
      });
      console.log(
        `${out}: ${res.sections} Abschnitte, ${res.tools} Tools, ${res.aliases} Aliase, ${res.skipped.length} nicht exportiert`,
      );
      return 0;
    }

    case 'import-texts': {
      const reader = localRepoReader(
        path.resolve(values.repos ?? process.env.REPOS_DIR ?? '../repos'),
      );
      const sources = TextSourcesSchema.parse(
        JSON.parse(await readFile(path.join(KB_DIR, 'text-sources.json'), 'utf8')),
      );
      const isImport = (file: string): boolean => file.endsWith('.import.json');
      const previous = kb.files.filter((f) => isImport(f.file)).flatMap((f) => f.data.sections);
      const manual = kb.files.filter((f) => !isImport(f.file)).flatMap((f) => f.data.sections);
      const result = await importTexts(kb.manifest, sources, reader, previous, manual);

      await mkdir('out', { recursive: true });
      const reportFile = path.join('out', `textimport-${today()}.md`);
      await writeFile(reportFile, renderImportReport(today(), result, previous), 'utf8');
      // Fehlende Quellen (z. B. falscher --repos-Pfad) dürfen keine Importdateien löschen
      // oder überschreiben: Bericht schreiben, Wissensbasis unverändert lassen.
      if (result.missing.length) {
        console.error(
          `${result.missing.length} Quellen fehlen, Wissensbasis nicht geändert. Bericht: ${reportFile}`,
        );
        return 2;
      }
      const dir = path.join(KB_DIR, 'sections');
      const byTool = new Map<string, typeof result.sections>();
      for (const s of result.sections) byTool.set(s.tool_id, [...(byTool.get(s.tool_id) ?? []), s]);
      for (const f of kb.files.filter((x) => isImport(x.file))) {
        if (!byTool.has(f.data.tool_id)) await unlink(f.file);
      }
      for (const [tool, sections] of byTool) {
        await writeFile(
          path.join(dir, `${tool}.import.json`),
          JSON.stringify({ tool_id: tool, sections }, null, 2) + '\n',
          'utf8',
        );
      }
      console.log(
        `${result.sections.length} Abschnitte übernommen, ${result.dropped.length} verworfen, ${result.missing.length} Quellen fehlen. Bericht: ${reportFile}`,
      );
      return result.missing.length ? 2 : 0;
    }

    case 'search': {
      const lang = values.lang as Lang;
      if (!LANGS.includes(lang) || !positionals[0]) {
        console.error('Aufruf: search "<frage>" [--lang de|en] [--page <tool_id>] [--db <datei>]');
        return 1;
      }
      const result = await withIndex(kb, values.db, (i) =>
        i.search(positionals.join(' '), { lang, pageTool: values.page }),
      );
      console.log(describeResult(result));
      if (result.kind === 'answer')
        for (const h of result.hits)
          console.log(`\n[${h.score.toFixed(2)}] ${h.title}\n${h.content}`);
      return 0;
    }

    case 'search-eval': {
      const { questions } = SearchQuestionsSchema.parse(
        JSON.parse(await readFile(path.join(KB_DIR, 'search-questions.json'), 'utf8')),
      );
      const rows = await withIndex(kb, values.db, (i) => runSearchEval(i, questions));
      for (const r of rows.filter((x) => !x.ok))
        console.log(`FEHLER [${r.question.lang}] ${r.question.q}\n  ${r.problem}`);
      const ok = rows.filter((r) => r.ok).length;
      console.log(`${ok} von ${rows.length} Testfragen bestanden`);
      return ok === rows.length ? 0 : 1;
    }

    default:
      console.error(
        'Befehle: validate | check | approve | export | import-texts | search | search-eval',
      );
      return 1;
  }
}

main(process.argv.slice(2)).then(
  (code) => process.exit(code),
  (e: unknown) => {
    console.error((e as Error).message);
    process.exit(1);
  },
);
