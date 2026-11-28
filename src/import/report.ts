/** Erstellt den Prüfbericht (Markdown) nach einem Importlauf. */
import type { Finding } from '../kb/rules.js';
import type { Section } from '../kb/schema.js';
import type { SourceChange } from './changes.js';
import type { FactResult } from './facts.js';

export interface ReportInput {
  date: string;
  findings: Finding[];
  changes: SourceChange[];
  facts: FactResult[];
  sections: Section[];
  liveChecked: boolean;
}

export interface AffectedSection {
  id: string;
  reasons: string[];
}

/** Abschnitte, deren Nachweise oder Fakten von Änderungen/Abweichungen betroffen sind. */
export function affectedSections(
  sections: Section[],
  changes: SourceChange[],
  facts: FactResult[],
): AffectedSection[] {
  const changed = changes.filter((c) => c.kind !== 'unverändert');
  const badFacts = facts.filter((f) => f.status !== 'ok');
  const out: AffectedSection[] = [];
  for (const s of sections) {
    const reasons: string[] = [];
    for (const c of changed) {
      if (s.provenance.some((p) => p.repo === c.repo && p.path === c.path))
        reasons.push(`Quelle ${c.kind}: ${c.repo}/${c.path}`);
    }
    for (const f of badFacts) {
      if (s.facts.includes(f.fact)) reasons.push(`Fakt ${f.fact} (${f.source}): ${f.status}`);
    }
    if (reasons.length) out.push({ id: s.id, reasons });
  }
  return out;
}

export function renderReport(r: ReportInput): string {
  const lines: string[] = [];
  const count = (st: string) => r.facts.filter((f) => f.status === st).length;
  const errors = r.findings.filter((f) => f.severity === 'fehler');
  const warnings = r.findings.filter((f) => f.severity === 'warnung');
  const firstRun = r.changes.length > 0 && r.changes.every((c) => c.kind === 'neu');
  const changed = r.changes.filter(
    (c) => c.kind !== 'unverändert' && !(firstRun && c.kind === 'neu'),
  );
  // Erstlauf: alle Quellen sind „neu“; betroffen sind dann nur Abschnitte mit Faktenabweichungen.
  const affected = affectedSections(r.sections, firstRun ? [] : r.changes, r.facts);

  lines.push(`# Prüfbericht Wissensbasis – ${r.date}`, '');
  lines.push('## Zusammenfassung', '');
  lines.push(
    `- Abschnitte: ${r.sections.length} (freigegeben: ${r.sections.filter((s) => s.status === 'freigegeben').length})`,
  );
  lines.push(`- Regelverstöße: ${errors.length} Fehler, ${warnings.length} Warnungen`);
  lines.push(
    firstRun
      ? `- Erstlauf: ${r.changes.length} Quelldateien erfasst (Stand mit --save-state speichern)`
      : `- Quelldateien geändert/neu/entfernt: ${changed.length} von ${r.changes.length}`,
  );
  lines.push(
    `- Fakten: ${count('ok')} ok, ${count('abweichung')} Abweichungen, ${count('nicht_gefunden')} nicht gefunden, ${count('fehler')} Fehler` +
      (r.liveChecked ? '' : ' (Live-Abgleich nicht ausgeführt)'),
  );
  lines.push(`- Zu prüfende Abschnitte: ${affected.length}`, '');

  if (r.facts.some((f) => f.status !== 'ok')) {
    lines.push(
      '## Widersprüche und fehlende Fakten',
      '',
      '| Fakt | Quelle | Status | Erwartet | Gefunden |',
      '|---|---|---|---|---|',
    );
    for (const f of r.facts.filter((x) => x.status !== 'ok')) {
      lines.push(
        `| ${f.fact} | ${f.source} | ${f.status} | ${esc(f.expected)} | ${esc(f.actual ?? f.detail ?? '–')} |`,
      );
    }
    lines.push('');
  }
  if (changed.length) {
    lines.push('## Geänderte Quellen', '');
    for (const c of changed)
      lines.push(
        `- ${c.kind}: ${c.repo}/${c.path} (Commit ${c.commit?.slice(0, 10) ?? '–'}, Tool ${c.tool})`,
      );
    lines.push('');
  }
  if (affected.length) {
    lines.push('## Abschnitte zur Prüfung', '');
    for (const a of affected) lines.push(`- ${a.id}: ${a.reasons.join('; ')}`);
    lines.push('');
  }
  if (r.findings.length) {
    lines.push('## Regelprüfung', '');
    for (const f of [...errors, ...warnings])
      lines.push(`- ${f.severity}: ${f.section ?? f.tool ?? ''} – ${f.message}`);
    lines.push('');
  }
  return lines.join('\n');
}

function esc(s: string): string {
  return s.replace(/\|/g, '\\|').slice(0, 120);
}
