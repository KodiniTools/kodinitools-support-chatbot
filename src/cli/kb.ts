/**
 * Kommandozeile der Wissensbasis.
 *
 *   tsx src/cli/kb.ts validate
 *   tsx src/cli/kb.ts check   [--repos <dir>] [--live] [--mark] [--save-state]
 *   tsx src/cli/kb.ts approve <abschnitt-id | tool_id> [--by <name>]
 *   tsx src/cli/kb.ts export  [--out <datei>] [--include-drafts]
 *
 * Umgebungsvariablen: KB_DIR (Standard ./kb), REPOS_DIR (Standard ../repos)
 */
import { mkdir, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { parseArgs } from 'node:util';
import { exportSqlite } from '../export/sqlite.js';
import { readState, snapshot, writeState } from '../import/changes.js';
import { checkLiveFacts, checkRepoFacts, type FactResult } from '../import/facts.js';
import { localRepoReader } from '../import/repo.js';
import { affectedSections, renderReport } from '../import/report.js';
import { contentHash, loadKnowledgeBase } from '../kb/load.js';
import { checkKnowledgeBase } from '../kb/rules.js';

const KB_DIR = path.resolve(process.env.KB_DIR ?? 'kb');
const today = (): string => new Date().toISOString().slice(0, 10);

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
      for (const f of kb.files) {
        let dirty = false;
        for (const s of f.data.sections) {
          if (s.id !== target && s.tool_id !== target) continue;
          s.status = 'freigegeben';
          s.approved = { hash: contentHash(s), date: today(), by: values.by ?? 'kodini' };
          dirty = true;
          n++;
        }
        if (dirty) await writeFile(f.file, JSON.stringify(f.data, null, 2) + '\n', 'utf8');
      }
      console.log(`${n} Abschnitte freigegeben`);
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

    default:
      console.error('Befehle: validate | check | approve | export');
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
