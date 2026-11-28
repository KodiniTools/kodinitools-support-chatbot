/**
 * Inhaltliche Prüfregeln für die Wissensbasis.
 * Ziel: Besuchertexte enthalten keine internen Details und passen zum Manifest.
 */
import { isApproved } from './load.js';
import { LANGS, type Manifest, type Section } from './schema.js';

export type Severity = 'fehler' | 'warnung';
export interface Finding {
  severity: Severity;
  section?: string;
  tool?: string;
  message: string;
}

/** Feste Muster, die nie in Besuchertexten stehen dürfen. */
export const FORBIDDEN_PATTERNS: { re: RegExp; why: string }[] = [
  { re: /\b(?:localhost|127\.0\.0\.1|0\.0\.0\.0)\b/i, why: 'lokale Adresse' },
  { re: /:\d{4,5}\b(?!\s*(?:kbps|MB|GB|Min|px))/, why: 'möglicher Port' },
  { re: /\/(?:var|etc|home|root|opt|srv)\//, why: 'Serverpfad' },
  { re: /\b[\w-]+\/[\w./-]+\.(?:ts|js|vue|py|php|json|cjs|mjs)\b/, why: 'Quellcode-Pfad' },
  { re: /github\.com|gitlab\.com/i, why: 'Repo-Link' },
  {
    re: /\b(?:api[_-]?key|secret|token)\b|\b(?:password|passwort|kennwort)\s*[:=]/i,
    why: 'Zugangsdaten-Begriff',
  },
  { re: /\bpm2\b|\bnginx\b|\bsystemd\b/i, why: 'Infrastrukturdetail' },
  { re: /\/api\//i, why: 'interner API-Pfad' },
  { re: /[\w.+-]+@[\w-]+\.[\w.]+/, why: 'E-Mail-Adresse' },
];

const URL_RE = /https?:\/\/[^\s)<>"']+/g;

export function checkKnowledgeBase(manifest: Manifest, sections: Section[]): Finding[] {
  const findings: Finding[] = [];
  const tools = new Map(manifest.tools.map((t) => [t.tool_id, t]));
  const factIds = new Set(manifest.tools.flatMap((t) => t.facts.map((f) => f.id)));
  const excluded = new Set(manifest.excluded_tools);
  const repoNames = manifest.repos.map((r) => r.name);
  const extraTerms = manifest.forbidden_terms;
  const ids = new Set<string>();

  for (const t of manifest.tools) {
    if (excluded.has(t.tool_id)) {
      findings.push({
        severity: 'fehler',
        tool: t.tool_id,
        message: 'Ausgeschlossenes Tool steht im Manifest',
      });
    }
    if (t.repo && !manifest.repos.some((r) => r.name === t.repo)) {
      findings.push({
        severity: 'fehler',
        tool: t.tool_id,
        message: `Repo ${t.repo} fehlt in repos`,
      });
    }
    for (const f of t.facts) {
      if (!f.id.startsWith(`${t.tool_id}.`)) {
        findings.push({
          severity: 'fehler',
          tool: t.tool_id,
          message: `Fakt ${f.id} gehört nicht zu diesem Tool`,
        });
      }
      if (f.repo_check && !t.allowed_files.includes(f.repo_check.path)) {
        findings.push({
          severity: 'fehler',
          tool: t.tool_id,
          message: `Fakt ${f.id}: ${f.repo_check.path} ist nicht in allowed_files`,
        });
      }
      for (const p of [f.repo_check?.pattern, f.live_check?.pattern]) {
        if (p === undefined) continue;
        try {
          new RegExp(p);
        } catch {
          findings.push({
            severity: 'fehler',
            tool: t.tool_id,
            message: `Fakt ${f.id}: ungültiges Muster`,
          });
        }
      }
    }
  }

  for (const s of sections) {
    const at = { section: s.id, tool: s.tool_id };
    if (ids.has(s.id))
      findings.push({ severity: 'fehler', ...at, message: 'Doppelte Abschnitts-ID' });
    ids.add(s.id);

    const [idTool, idTopic, , idLang] = s.id.split('.');
    if (idTool !== s.tool_id || idTopic !== s.topic || idLang !== s.lang) {
      findings.push({ severity: 'fehler', ...at, message: 'ID passt nicht zu tool_id/topic/lang' });
    }
    if (excluded.has(s.tool_id)) {
      findings.push({ severity: 'fehler', ...at, message: 'Abschnitt zu ausgeschlossenem Tool' });
    }
    const tool = tools.get(s.tool_id);
    if (!tool) {
      findings.push({ severity: 'fehler', ...at, message: 'tool_id fehlt im Manifest' });
    } else if (!tool.published) {
      findings.push({ severity: 'fehler', ...at, message: 'Tool ist nicht veröffentlicht' });
    }
    for (const f of s.facts) {
      if (!factIds.has(f))
        findings.push({ severity: 'fehler', ...at, message: `Unbekannter Fakt ${f}` });
    }

    const visible = [s.title, s.content, ...s.keywords].join('\n');
    for (const { re, why } of FORBIDDEN_PATTERNS) {
      const m = visible.match(re);
      if (m)
        findings.push({
          severity: 'fehler',
          ...at,
          message: `Unzulässig im Besuchertext (${why}): „${m[0]}“`,
        });
    }
    for (const term of [...repoNames, ...extraTerms]) {
      if (term.length >= 4 && visible.includes(term) && !isPublicName(term, manifest)) {
        findings.push({
          severity: 'fehler',
          ...at,
          message: `Interner Begriff im Besuchertext: „${term}“`,
        });
      }
    }
    for (const u of [...visible.matchAll(URL_RE)].map((m) => m[0])) {
      if (new URL(u).hostname !== 'kodinitools.com') {
        findings.push({
          severity: 'fehler',
          ...at,
          message: `Externer Link im Besuchertext: ${u}`,
        });
      }
    }
    if (s.status === 'freigegeben' && !isApproved(s)) {
      findings.push({
        severity: 'warnung',
        ...at,
        message:
          'Text wurde nach der Freigabe geändert; wird nicht exportiert, bis er erneut freigegeben ist',
      });
    }
  }

  // Abdeckung: jedes veröffentlichte Tool braucht mindestens Bedienung + Technik in beiden Sprachen.
  for (const t of manifest.tools.filter((x) => x.published && x.tool_id !== 'startseite')) {
    for (const lang of LANGS) {
      for (const topic of ['bedienung', 'technik'] as const) {
        if (
          !sections.some((s) => s.tool_id === t.tool_id && s.lang === lang && s.topic === topic)
        ) {
          findings.push({
            severity: 'warnung',
            tool: t.tool_id,
            message: `Kein Abschnitt ${topic}/${lang}`,
          });
        }
      }
    }
  }
  return findings;
}

/** Repo-Namen, die zugleich öffentliche Tool-Namen sind (z. B. „Alarmtool“), sind erlaubt. */
function isPublicName(term: string, manifest: Manifest): boolean {
  const lc = term.toLowerCase();
  return manifest.tools.some(
    (t) =>
      t.name.de.toLowerCase() === lc ||
      t.name.en.toLowerCase() === lc ||
      t.aliases.some((a) => a.toLowerCase() === lc),
  );
}
