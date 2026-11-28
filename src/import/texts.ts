/**
 * Übernimmt öffentliche Besuchertexte aus den Repos als Entwurfsabschnitte:
 *
 * - FAQ-Einträge der Tools (Übersetzungsdateien, Inline-Skripte in HTML/Vue)
 * - Blog-Artikel der Startseite (je Zwischenüberschrift ein Abschnitt)
 *
 * Quellen stehen in `kb/text-sources.json`. Ergebnis sind `kb/sections/<tool>.import.json`.
 * Alle Abschnitte entstehen als „entwurf“. Freigaben bleiben erhalten, solange der Text gleich
 * bleibt. Einträge, die gegen die Regeln verstoßen, werden verworfen und im Bericht genannt.
 * Hinweise auf mögliche Widersprüche zum Code stehen in `review_note`.
 */
import { z } from 'zod';
import { contentHash } from '../kb/load.js';
import { checkKnowledgeBase } from '../kb/rules.js';
import type { Lang, Manifest, Section, Tool } from '../kb/schema.js';
import { sha256, type RepoReader } from './repo.js';
import { findQaPairs, flattenJson, flattenScript, pickRoot, type FlatStrings } from './strings.js';

// ---------- Konfiguration ----------

const kodiniUrl = z
  .string()
  .url()
  .refine((u) => new URL(u).hostname === 'kodinitools.com', 'Nur URLs auf kodinitools.com');

const SourceRefSchema = z.object({
  file: z.string().min(1),
  /** Pfadsegment, unter dem die Sprache liegt (Standard: Sprachcode, falls vorhanden). */
  root: z.string().optional(),
});

export const FaqSourceSchema = z.object({
  tool_id: z.string().min(1),
  repo: z.string().min(1),
  /** Regex für Schlüssel, die als FAQ gelten (Standard „faq“, ohne Groß-/Kleinschreibung). */
  filter: z.string().default('faq'),
  de: SourceRefSchema,
  en: SourceRefSchema.optional(),
});
export type FaqSource = z.infer<typeof FaqSourceSchema>;

/**
 * Ergebnis einer Prüfung am Code. `ok`: Text stimmt, Prüfhinweis entfällt. `korrigiert`: Der
 * Website-Text weicht vom Code ab; der Bot nutzt `content` (Stand Code), bis die Website angepasst
 * ist. `source_hash` (sha256 des Quelltexts, 12 Zeichen) erkennt spätere Änderungen der Quelle.
 */
export const CheckSchema = z
  .object({
    id: z.string().regex(/\.(de|en)$/),
    verdict: z.enum(['ok', 'korrigiert']),
    reason: z.string().min(1),
    source_hash: z.string().regex(/^[0-9a-f]{12}$/),
    content: z.string().min(20).max(2500).optional(),
  })
  .refine((c) => c.verdict !== 'korrigiert' || c.content, {
    message: 'verdict „korrigiert“ braucht content',
  });
export type Check = z.infer<typeof CheckSchema>;

export const TextSourcesSchema = z.object({
  schema_version: z.literal(1),
  blog: z
    .object({
      repo: z.string().min(1),
      dir: z.object({ de: z.string().min(1), en: z.string().min(1) }),
      url: z.object({ de: kodiniUrl, en: kodiniUrl }),
      /** Artikel ohne Link auf ein bestimmtes Tool gehören zu diesem Tool. */
      fallback_tool: z.string().default('startseite'),
    })
    .optional(),
  faq: z.array(FaqSourceSchema).default([]),
  /** Abschnitts-IDs ohne Sprachendung (z. B. `favicon-tool.faq.q3`), die nie übernommen werden. */
  skip: z.array(z.string()).default([]),
  /** Am Code geprüfte Abschnitte (volle ID mit Sprache). */
  checked: z.array(CheckSchema).default([]),
});
export type TextSources = z.infer<typeof TextSourcesSchema>;

/** Leseschnittstelle; `listDir` wird nur für Blog-Verzeichnisse gebraucht. */
export interface TextReader extends RepoReader {
  listDir(repo: string, dir: string): Promise<string[] | null>;
}

// ---------- Ergebnis ----------

export interface Dropped {
  id: string;
  reason: string;
}

export interface Contradiction {
  id: string;
  title: string;
  reason: string;
  /** Quelle hat sich seit der Prüfung geändert. */
  stale: boolean;
}

export interface ImportResult {
  sections: Section[];
  dropped: Dropped[];
  missing: string[];
  /** Website-Texte, die laut Code falsch sind (Bot nutzt die Korrektur). */
  contradictions: Contradiction[];
  /** Am Code geprüft und bestätigt. */
  confirmed: string[];
  /** Prüfeinträge ohne passenden Abschnitt. */
  unusedChecks: string[];
  /** sha256-Kurzwert des Quelltexts je Abschnitt (für neue Prüfeinträge). */
  sourceHashes: Map<string, string>;
}

/** Kurzwert eines Quelltexts für `checked[].source_hash`. */
export const sourceHash = (content: string): string => sha256(content).slice(0, 12);

const MAX_CONTENT = 2400;

// ---------- Texthilfen ----------

const ENTITIES: Record<string, string> = {
  nbsp: ' ',
  amp: '&',
  quot: '"',
  apos: "'",
  lt: '<',
  gt: '>',
  ndash: '–',
  mdash: '—',
  hellip: '…',
  bdquo: '„',
  ldquo: '“',
  rdquo: '”',
  lsquo: '‘',
  rsquo: '’',
  sbquo: '‚',
  laquo: '«',
  raquo: '»',
  auml: 'ä',
  ouml: 'ö',
  uuml: 'ü',
  Auml: 'Ä',
  Ouml: 'Ö',
  Uuml: 'Ü',
  szlig: 'ß',
  euro: '€',
  times: '×',
  rarr: '→',
  middot: '·',
  deg: '°',
  shy: '',
};

export function decodeEntities(s: string): string {
  return s.replace(/&(#x[0-9a-f]+|#\d+|[a-z]+);/gi, (m, e: string) => {
    if (e[0] === '#') {
      const n = e[1] === 'x' || e[1] === 'X' ? parseInt(e.slice(2), 16) : parseInt(e.slice(1), 10);
      return Number.isFinite(n) ? String.fromCodePoint(n) : m;
    }
    return ENTITIES[e] ?? m;
  });
}

/** HTML → lesbarer Text mit Absätzen, Listenpunkten und Tabellenzeilen. */
export function htmlToBlocks(html: string): string {
  const t = html
    .replace(/<!--[\s\S]*?-->/g, ' ')
    .replace(/<(script|style|figure|svg|noscript)\b[\s\S]*?<\/\1>/gi, ' ')
    .replace(/<br\s*\/?>/gi, '\n')
    .replace(/<li\b[^>]*>/gi, '\n- ')
    .replace(/<\/(p|div|h[1-6]|li|ul|ol|tr|table|section|details|summary|blockquote)>/gi, '\n')
    .replace(/<\/(td|th)>/gi, ' | ')
    .replace(/<[^>]+>/g, ' ');
  return decodeEntities(t)
    .split('\n')
    .map((l) =>
      l
        .replace(/[ \t]+/g, ' ')
        .replace(/\s*\|\s*$/, '')
        .trim(),
    )
    .filter((l) => l && l !== '-')
    .join('\n');
}

const inline = (s: string): string =>
  htmlToBlocks(s)
    .replace(/\s*\n\s*/g, ' ')
    .trim();

export function slugify(s: string, max = 50): string {
  const out = s
    .toLowerCase()
    .replace(/ä/g, 'ae')
    .replace(/ö/g, 'oe')
    .replace(/ü/g, 'ue')
    .replace(/ß/g, 'ss')
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '')
    .slice(0, max)
    .replace(/-+$/g, '');
  return out || 'x';
}

const STOP = new Set(
  (
    'aber alle als also auch auf aus bei bin bis das dass dem den der des die dies diese dieser ein eine einem einen einer es für gibt hat ich ihr ihre im in ist ja kann man mit nach nicht noch nur ob oder sich sie sind so über um und uns von vor was welche welcher welches wenn wer wie wird wo zu zum zur ' +
    'about after all also and any are can could does for from has have how into its more not only that the their them then there these this what when where which who why will with you your'
  ).split(' '),
);

/** Stichwörter aus Frage/Überschrift; mindestens zwei (sonst ergänzt um Tool-Aliase). */
export function keywordsFor(text: string, tool: Tool | undefined): string[] {
  const words = text
    .toLowerCase()
    .split(/[^a-zäöüß0-9]+/)
    .filter((w) => w.length >= 4 && !STOP.has(w));
  const kw = [...new Set(words)].slice(0, 8);
  for (const a of tool?.aliases ?? []) {
    if (kw.length >= 3) break;
    if (!kw.includes(a.toLowerCase())) kw.push(a.toLowerCase());
  }
  while (kw.length < 2) kw.push(kw.length ? 'kodinitools' : 'hilfe');
  return kw;
}

function clampTitle(t: string): string {
  const s = t.replace(/\s+/g, ' ').trim();
  return s.length <= 140 ? s : s.slice(0, 137).replace(/\s+\S*$/, '') + ' …';
}

/** Teilt lange Texte an Absatzgrenzen in Stücke ≤ MAX_CONTENT. */
export function splitContent(text: string, max = MAX_CONTENT): string[] {
  if (text.length <= max) return [text];
  const parts: string[] = [];
  let cur = '';
  for (const para of text.split('\n')) {
    const p = para.length > max ? para.slice(0, max) : para;
    if (cur && cur.length + 1 + p.length > max) {
      parts.push(cur);
      cur = p;
    } else cur = cur ? `${cur}\n${p}` : p;
  }
  if (cur) parts.push(cur);
  return parts;
}

// ---------- Hinweise auf mögliche Widersprüche ----------

/** Formulierungen, die reine Browser-Verarbeitung behaupten (DE/EN). */
const CLAIMS_LOCAL_ONLY: RegExp[] = [
  /nicht (?:auf (?:einen|unsere[nm]?|den) )?Server/i,
  /nicht hochgeladen|niemals[^.]{0,40}(?:hochgeladen|Server|übertragen)/i,
  /kein(?:e|en)? (?:Upload|Daten\w*)\b[^.]{0,60}(?:gesendet|übertragen|hochgeladen|gespeichert)|keine Daten/i,
  /verl(?:ä|a)ss\w*[^.]{0,30}\b(?:nie|niemals)\b|\bkein\w* \w+ verl(?:ä|a)ss\w*/i,
  /bleib\w*[^.]{0,30}(?:auf|in) (?:Ihrem|deinem) (?:Gerät|Browser|Computer|Rechner)/i,
  /(?:vollständig|ausschlie(?:ß|ss)lich|komplett|nur|100 ?%) (?:lokal|im Browser|in (?:Ihrem|deinem) Browser)/i,
  /never (?:leaves?|uploaded|sent)|not uploaded|nothing is uploaded|no server/i,
  /no (?:data|files?|images?) (?:is |are )?(?:ever )?(?:sent|uploaded|transferred|stored|leaves?)/i,
  /stays? (?:\w+ )?(?:locally|on your (?:device|computer)|in your browser)/i,
  /(?:entirely|completely|exclusively|only|100 ?%) (?:local(?:ly)?|in (?:your|the) browser)/i,
];

const SIZE_RE = /(\d+(?:[.,]\d+)?)\s?(MB|GB)\b/g;

/** Prüfhinweise für einen Besuchertext (leer = unauffällig). */
export function reviewHints(text: string, tool: Tool | undefined): string[] {
  if (!tool) return [];
  const hints: string[] = [];
  if (
    (tool.processing === 'server' || tool.processing === 'hybrid') &&
    CLAIMS_LOCAL_ONLY.some((re) => re.test(text))
  ) {
    hints.push(
      tool.processing === 'server'
        ? 'Text behauptet reine Browser-Verarbeitung; laut Code verarbeitet das Tool auf dem Server.'
        : 'Text behauptet reine Browser-Verarbeitung; laut Code verarbeitet das Tool teilweise auf dem Server.',
    );
  }
  const known = new Set(
    tool.facts.filter((f) => /mb|gb/i.test(`${f.id} ${f.description}`)).map((f) => f.expected),
  );
  if (known.size) {
    for (const m of text.matchAll(SIZE_RE)) {
      const v = (m[1] ?? '').replace(',', '.');
      if (!known.has(v) && !known.has(`${v} ${m[2]}`)) {
        hints.push(`Größenangabe ${m[0]} ist nicht durch einen geprüften Fakt belegt.`);
        break;
      }
    }
  }
  return hints;
}

// ---------- Lesen ----------

async function readStrings(
  reader: RepoReader,
  repo: string,
  ref: z.infer<typeof SourceRefSchema>,
  lang: Lang,
): Promise<FlatStrings | null> {
  const raw = await reader.readText(repo, ref.file);
  if (raw === null) return null;
  let all: FlatStrings;
  if (ref.file.endsWith('.json')) all = flattenJson(raw);
  else if (/\.(html|vue)$/.test(ref.file)) {
    all = new Map();
    const blocks = [...raw.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/gi)].map(
      (m) => m[1] ?? '',
    );
    blocks.forEach((b, i) => {
      for (const [k, v] of flattenScript(b, 'inline.ts')) all.set(`s${i}.${k}`, v);
    });
    // Statisches HTML-FAQ: <details><summary>Frage</summary> Antwort </details>
    let n = 0;
    for (const m of raw.matchAll(
      /<details\b[^>]*>\s*<summary\b[^>]*>([\s\S]*?)<\/summary>([\s\S]*?)<\/details>/gi,
    )) {
      all.set(`html.faq.${n}.q`, inline(m[1] ?? ''));
      all.set(`html.faq.${n}.a`, htmlToBlocks(m[2] ?? ''));
      n++;
    }
  } else all = flattenScript(raw, ref.file);
  const root = ref.root ?? lang;
  const picked = pickRoot(all, root);
  return picked.size ? picked : ref.root ? new Map() : all;
}

// ---------- Aufbau der Abschnitte ----------

interface Draft {
  idBase: string;
  tool_id: string;
  lang: Lang;
  topic: Section['topic'];
  title: string;
  content: string;
  public_url: string;
  provenance: Section['provenance'];
  keywordSource: string;
}

function toolUrl(tool: Tool | undefined, manifest: Manifest, lang: Lang): string {
  return (tool?.public_url ?? manifest.site.overview_url)[lang];
}

async function faqDrafts(
  src: FaqSource,
  manifest: Manifest,
  reader: RepoReader,
  missing: string[],
): Promise<Draft[]> {
  const tool = manifest.tools.find((t) => t.tool_id === src.tool_id);
  const commit = (await reader.headCommit(src.repo)) ?? '0000000';
  const filter = new RegExp(src.filter, 'i');
  const drafts: Draft[] = [];
  for (const lang of ['de', 'en'] as const) {
    const ref = src[lang];
    if (!ref) continue;
    const strings = await readStrings(reader, src.repo, ref, lang);
    if (!strings) {
      missing.push(`${src.repo}/${ref.file}`);
      continue;
    }
    for (const qa of findQaPairs(strings, (k) => filter.test(k))) {
      const question = inline(qa.question);
      const answer = htmlToBlocks(qa.answer);
      if (question.length < 3 || answer.length < 20) continue;
      drafts.push({
        idBase: `${src.tool_id}.faq.${slugify(qa.key, 60)}`,
        tool_id: src.tool_id,
        lang,
        topic: 'faq',
        title: question,
        content: answer,
        public_url: toolUrl(tool, manifest, lang),
        provenance: [{ repo: src.repo, commit: commit.slice(0, 10), path: ref.file }],
        keywordSource: question,
      });
    }
  }
  return drafts;
}

interface BlogArticle {
  slug: string;
  title: string;
  alternate?: string | undefined;
  body: string;
}

export function parseBlogArticle(slug: string, raw: string): BlogArticle {
  const fm = /^---\n([\s\S]*?)\n---\n?/.exec(raw);
  const head = fm?.[1] ?? '';
  const body = fm ? raw.slice(fm[0].length) : raw;
  const field = (name: string): string | undefined => {
    const m = new RegExp(`^${name}:\\s*(.+)$`, 'm').exec(head);
    return m?.[1]?.trim().replace(/^["']|["']$/g, '');
  };
  const h1 = /<h1\b[^>]*>([\s\S]*?)<\/h1>/i.exec(body);
  return {
    slug,
    title: h1 ? inline(h1[1] ?? '') : (field('title') ?? slug),
    alternate: field('alternate'),
    body,
  };
}

/** Werkzeug eines Artikels: erster Link auf eine Tool-Seite, sonst Fallback. */
export function blogTool(body: string, manifest: Manifest, fallback: string): string {
  const paths = manifest.tools
    .filter((t) => t.tool_id !== 'startseite')
    .map((t) => ({ id: t.tool_id, path: new URL(t.public_url.de).pathname }))
    .sort((a, b) => b.path.length - a.path.length);
  for (const m of body.matchAll(/href="https:\/\/kodinitools\.com(\/[^"?#]*)/g)) {
    const p = m[1] ?? '';
    const hit = paths.find((x) => p === x.path || p.startsWith(x.path) || `${p}/` === x.path);
    if (hit) return hit.id;
  }
  return fallback;
}

/** Zerlegt einen Artikel in Einleitung + je <h2> einen Teil. */
export function blogParts(body: string): { title: string | null; html: string }[] {
  const cleaned = body
    .replace(/<h1\b[\s\S]*?<\/h1>/i, '')
    .replace(/<div class="blog-meta"[\s\S]*?<\/div>/i, '')
    .replace(/<p class="blog-cta-inline"[\s\S]*?<\/p>/gi, '')
    .replace(/<(section|div|aside) class="blog-(?:cta|related)\b[\s\S]*$/i, '');
  const pieces = cleaned.split(/<h2\b[^>]*>/i);
  const out: { title: string | null; html: string }[] = [];
  pieces.forEach((p, i) => {
    if (i === 0) out.push({ title: null, html: p });
    else {
      const end = p.search(/<\/h2>/i);
      out.push({ title: inline(p.slice(0, end)), html: p.slice(end + 5) });
    }
  });
  return out;
}

async function blogDrafts(
  cfg: NonNullable<TextSources['blog']>,
  manifest: Manifest,
  reader: TextReader,
  missing: string[],
): Promise<Draft[]> {
  const commit = ((await reader.headCommit(cfg.repo)) ?? '0000000').slice(0, 10);
  const drafts: Draft[] = [];
  const articles: Record<Lang, BlogArticle[]> = { de: [], en: [] };
  for (const lang of ['de', 'en'] as const) {
    const names = await reader.listDir(cfg.repo, cfg.dir[lang]);
    if (!names) {
      missing.push(`${cfg.repo}/${cfg.dir[lang]}`);
      continue;
    }
    for (const n of names.filter((x) => x.endsWith('.html')).sort()) {
      const raw = await reader.readText(cfg.repo, `${cfg.dir[lang]}/${n}`);
      if (raw !== null) articles[lang].push(parseBlogArticle(n.replace(/\.html$/, ''), raw));
    }
  }
  // Gemeinsame ID-Basis: deutscher Slug (englische Artikel verweisen per „alternate“ darauf)
  const deSlugOfEn = new Map<string, string>();
  for (const a of articles.de) if (a.alternate) deSlugOfEn.set(a.alternate, a.slug);
  for (const a of articles.en)
    if (a.alternate && !deSlugOfEn.has(a.slug)) deSlugOfEn.set(a.slug, a.alternate);
  const toolOfDe = new Map<string, string>();

  for (const lang of ['de', 'en'] as const) {
    for (const a of articles[lang]) {
      const base = lang === 'de' ? a.slug : (deSlugOfEn.get(a.slug) ?? a.slug);
      const toolId =
        (lang === 'en' ? toolOfDe.get(base) : undefined) ??
        blogTool(a.body, manifest, cfg.fallback_tool);
      if (lang === 'de') toolOfDe.set(base, toolId);
      const url = `${cfg.url[lang]}${a.slug}/`;
      const path = `${cfg.dir[lang]}/${a.slug}.html`;
      let n = 0;
      for (const part of blogParts(a.body)) {
        const text = htmlToBlocks(part.html);
        if (text.length < 20) continue;
        const chunks = splitContent(text);
        chunks.forEach((chunk, ci) => {
          const heading = part.title ? `${a.title}: ${part.title}` : a.title;
          const suffix =
            chunks.length > 1 ? (lang === 'de' ? ` (Teil ${ci + 1})` : ` (part ${ci + 1})`) : '';
          drafts.push({
            idBase: `${toolId}.anleitung.blog-${slugify(base, 40)}-${++n}`,
            tool_id: toolId,
            lang,
            topic: 'anleitung',
            title: clampTitle(heading + suffix),
            content: chunk,
            public_url: url,
            provenance: [{ repo: cfg.repo, commit, path }],
            keywordSource: `${part.title ?? ''} ${a.title}`,
          });
        });
      }
    }
  }
  return drafts;
}

// ---------- Hauptfunktion ----------

/**
 * Baut die Importabschnitte. `previous` sind die bisherigen Importabschnitte; ihre Freigabe
 * (und ein manuell gesetzter Status) bleibt erhalten, solange der sichtbare Text gleich ist.
 */
export async function importTexts(
  manifest: Manifest,
  sources: TextSources,
  reader: TextReader,
  previous: Section[] = [],
  otherSections: Section[] = [],
): Promise<ImportResult> {
  const missing: string[] = [];
  const dropped: Dropped[] = [];
  const drafts: Draft[] = [];
  const excluded = new Set(manifest.excluded_tools);
  const published = new Set(manifest.tools.filter((t) => t.published).map((t) => t.tool_id));

  if (sources.blog) drafts.push(...(await blogDrafts(sources.blog, manifest, reader, missing)));
  for (const src of sources.faq) drafts.push(...(await faqDrafts(src, manifest, reader, missing)));

  const prevById = new Map(previous.map((s) => [s.id, s]));
  const skip = new Set(sources.skip);
  const checks = new Map(sources.checked.map((c) => [c.id, c]));
  const usedChecks = new Set<string>();
  const contradictions: Contradiction[] = [];
  const confirmed: string[] = [];
  const sourceHashes = new Map<string, string>();
  const usedIds = new Set<string>();
  const seenText = new Set<string>();
  const candidates: Section[] = [];

  for (const d of drafts) {
    if (excluded.has(d.tool_id) || !published.has(d.tool_id)) {
      dropped.push({ id: d.idBase, reason: 'Tool ausgeschlossen oder nicht veröffentlicht' });
      continue;
    }
    if (skip.has(d.idBase)) {
      dropped.push({ id: `${d.idBase}.${d.lang}`, reason: 'in skip-Liste' });
      continue;
    }
    // Gleiche Frage aus zwei Quellen (z. B. Landingpage und FAQ-Seite) nur einmal übernehmen
    const dupKey = `${d.tool_id}|${d.lang}|${d.title.toLowerCase()}`;
    if (d.topic === 'faq' && seenText.has(dupKey)) continue;
    seenText.add(dupKey);

    let id = `${d.idBase}.${d.lang}`;
    for (let i = 2; usedIds.has(id); i++) id = `${d.idBase}-${i}.${d.lang}`;
    usedIds.add(id);

    const tool = manifest.tools.find((t) => t.tool_id === d.tool_id);
    let hints = reviewHints(`${d.title}\n${d.content}`, tool);
    let content = d.content.slice(0, MAX_CONTENT);
    const srcHash = sourceHash(content);
    sourceHashes.set(id, srcHash);
    const check = checks.get(id);
    if (check) {
      usedChecks.add(id);
      const stale = check.source_hash !== srcHash;
      hints = stale
        ? ['Quelltext hat sich seit der Prüfung am Code geändert; Prüfung wiederholen.']
        : [];
      if (check.verdict === 'korrigiert' && check.content) {
        content = check.content;
        contradictions.push({ id, title: d.title, reason: check.reason, stale });
      } else if (!stale) confirmed.push(id);
    }
    const s: Section = {
      id,
      tool_id: d.tool_id,
      lang: d.lang,
      topic: d.topic,
      status: 'entwurf',
      title: clampTitle(d.title),
      keywords: keywordsFor(d.keywordSource, tool),
      public_url: d.public_url,
      content,
      facts: [],
      provenance: d.provenance,
      ...(hints.length ? { review_note: hints.join(' ') } : {}),
    };
    const prev = prevById.get(id);
    if (prev && contentHash(prev) === contentHash(s)) {
      s.status = prev.status;
      if (prev.approved) s.approved = prev.approved;
    }
    candidates.push(s);
  }

  // Regelprüfung je Abschnitt: Abschnitte mit Fehlern werden nicht übernommen
  const findings = checkKnowledgeBase(manifest, [...otherSections, ...candidates]);
  const bad = new Map<string, string>();
  for (const f of findings)
    if (f.severity === 'fehler' && f.section && !bad.has(f.section)) bad.set(f.section, f.message);
  const otherIds = new Set(otherSections.map((s) => s.id));
  const sections: Section[] = [];
  for (const s of candidates) {
    const reason = bad.get(s.id);
    if (reason && !otherIds.has(s.id)) dropped.push({ id: s.id, reason });
    else if (otherIds.has(s.id)) dropped.push({ id: s.id, reason: 'ID bereits von Hand gepflegt' });
    else sections.push(s);
  }
  const unusedChecks = [...checks.keys()].filter((k) => !usedChecks.has(k));
  return { sections, dropped, missing, contradictions, confirmed, unusedChecks, sourceHashes };
}

export function renderImportReport(
  date: string,
  result: ImportResult,
  previous: Section[],
): string {
  const prevIds = new Set(previous.map((s) => s.id));
  const nowIds = new Set(result.sections.map((s) => s.id));
  const added = result.sections.filter((s) => !prevIds.has(s.id));
  const removed = previous.filter((s) => !nowIds.has(s.id));
  const changed = result.sections.filter((s) => {
    const p = previous.find((x) => x.id === s.id);
    return p && contentHash(p) !== contentHash(s);
  });
  const noted = result.sections.filter((s) => s.review_note);
  const byTool = new Map<string, number>();
  for (const s of result.sections) byTool.set(s.tool_id, (byTool.get(s.tool_id) ?? 0) + 1);

  const L: string[] = [`# Textimport – ${date}`, ''];
  L.push(
    `- Übernommene Abschnitte: ${result.sections.length} (neu ${added.length}, geändert ${changed.length}, entfallen ${removed.length})`,
    `- Am Code geprüft: ${result.confirmed.length} bestätigt, ${result.contradictions.length} Widersprüche (nach Code korrigiert)`,
    `- Offene Prüfhinweise: ${noted.length}`,
    `- Verworfen: ${result.dropped.length}`,
    `- Fehlende Quellen: ${result.missing.length}`,
    '',
    '## Abschnitte je Tool',
    '',
  );
  for (const [t, n] of [...byTool].sort()) L.push(`- ${t}: ${n}`);
  L.push('');
  if (result.contradictions.length) {
    L.push(
      '## Widersprüche: Website-Text weicht vom Code ab',
      '',
      'Der Bot antwortet nach dem Code (korrigierter Text in kb/text-sources.json). Der Text auf der Website wird später angepasst.',
      '',
    );
    for (const c of result.contradictions)
      L.push(`- ${c.id} – „${c.title}“: ${c.reason}${c.stale ? ' (Quelle seither geändert)' : ''}`);
    L.push('');
  }
  if (noted.length) {
    L.push('## Prüfhinweise (noch nicht am Code geprüft)', '');
    for (const s of noted)
      L.push(
        `- ${s.id} – „${s.title}“: ${s.review_note} (source_hash ${result.sourceHashes.get(s.id) ?? '–'})`,
      );
    L.push('');
  }
  if (result.unusedChecks.length) {
    L.push('## Prüfeinträge ohne Abschnitt', '');
    for (const id of result.unusedChecks) L.push(`- ${id}`);
    L.push('');
  }
  if (result.dropped.length) {
    L.push('## Verworfen', '');
    for (const d of result.dropped) L.push(`- ${d.id}: ${d.reason}`);
    L.push('');
  }
  if (result.missing.length) {
    L.push('## Fehlende Quellen', '');
    for (const m of result.missing) L.push(`- ${m}`);
    L.push('');
  }
  if (removed.length) {
    L.push('## Entfallen (Quelle geändert oder entfernt)', '');
    for (const s of removed)
      L.push(`- ${s.id}${s.status === 'freigegeben' ? ' (war freigegeben)' : ''}`);
    L.push('');
  }
  return L.join('\n');
}
