/**
 * Export der freigegebenen Abschnitte in eine SQLite-Datei mit FTS5-Index.
 * Enthält nur Besucherfelder: keine Nachweise, keine Prüfnotizen, keine Repo-Namen.
 * Laufzeit-Server lesen ausschließlich diese Datei.
 * sections_fts enthält gefalteten Text (fold); gesucht wird über src/search/index.ts.
 */
import { rm } from 'node:fs/promises';
import { DatabaseSync } from 'node:sqlite';
import { isApproved } from '../kb/load.js';
import type { Manifest, Section } from '../kb/schema.js';
import { fold } from '../search/text.js';

export interface ExportOptions {
  /** Nur für Tests und die Vorschau: Entwürfe mit exportieren. Im Betrieb immer false. */
  includeDrafts?: boolean;
  version: string;
}

export interface ExportResult {
  sections: number;
  tools: number;
  aliases: number;
  skipped: string[];
}

/** Normalisiert für die Suche: Kleinbuchstaben, ä→ae usw. als zusätzliche Schreibweise. */
export function normalizeAlias(s: string): string {
  return s
    .toLowerCase()
    .replace(/ä/g, 'ae')
    .replace(/ö/g, 'oe')
    .replace(/ü/g, 'ue')
    .replace(/ß/g, 'ss')
    .replace(/[-_/]+/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

export async function exportSqlite(
  file: string,
  manifest: Manifest,
  sections: Section[],
  opts: ExportOptions,
): Promise<ExportResult> {
  await rm(file, { force: true });
  const db = new DatabaseSync(file);
  try {
    db.exec(`
      PRAGMA journal_mode = DELETE;
      CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
      CREATE TABLE tools (
        tool_id TEXT PRIMARY KEY, name_de TEXT NOT NULL, name_en TEXT NOT NULL,
        processing TEXT, url_de TEXT NOT NULL, url_en TEXT NOT NULL, app_url_de TEXT, app_url_en TEXT
      );
      CREATE TABLE aliases (alias TEXT NOT NULL, tool_id TEXT NOT NULL REFERENCES tools(tool_id), PRIMARY KEY (alias, tool_id));
      CREATE TABLE sections (
        id TEXT PRIMARY KEY, tool_id TEXT NOT NULL REFERENCES tools(tool_id), lang TEXT NOT NULL,
        topic TEXT NOT NULL, title TEXT NOT NULL, keywords TEXT NOT NULL, content TEXT NOT NULL, public_url TEXT NOT NULL
      );
      CREATE VIRTUAL TABLE sections_fts USING fts5(
        title, keywords, content, tool_terms,
        id UNINDEXED, tool_id UNINDEXED, lang UNINDEXED, topic UNINDEXED,
        tokenize = 'unicode61 remove_diacritics 2'
      );
    `);

    const published = manifest.tools.filter(
      (t) => t.published && !manifest.excluded_tools.includes(t.tool_id),
    );
    const toolIds = new Set(published.map((t) => t.tool_id));
    const insTool = db.prepare('INSERT INTO tools VALUES (?, ?, ?, ?, ?, ?, ?, ?)');
    const insAlias = db.prepare('INSERT OR IGNORE INTO aliases VALUES (?, ?)');
    let aliasCount = 0;
    for (const t of published) {
      insTool.run(
        t.tool_id,
        t.name.de,
        t.name.en,
        t.processing,
        t.public_url.de,
        t.public_url.en,
        t.app_url?.de ?? null,
        t.app_url?.en ?? null,
      );
      const all = new Set(
        [t.name.de, t.name.en, ...t.aliases].flatMap((a) => [a.toLowerCase(), normalizeAlias(a)]),
      );
      for (const a of all) aliasCount += Number(insAlias.run(a, t.tool_id).changes);
    }

    const insSec = db.prepare('INSERT INTO sections VALUES (?, ?, ?, ?, ?, ?, ?, ?)');
    const insFts = db.prepare(
      'INSERT INTO sections_fts (title, keywords, content, tool_terms, id, tool_id, lang, topic) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
    );
    // Name und Aliase des Tools je Abschnitt: „Video“ in der Frage stärkt so alle Videokonverter-Abschnitte.
    const toolTerms = new Map(
      published.map((t) => [t.tool_id, fold([t.name.de, t.name.en, ...t.aliases].join(' | '))]),
    );
    const skipped: string[] = [];
    let n = 0;
    db.exec('BEGIN');
    for (const s of sections) {
      const ok =
        toolIds.has(s.tool_id) &&
        (isApproved(s) || (opts.includeDrafts === true && s.status !== 'zu_pruefen'));
      if (!ok) {
        skipped.push(s.id);
        continue;
      }
      // Suchbegriffe zusätzlich in ae/oe/ue-Schreibweise, damit „groesse“ auch „Größe“ findet.
      const kw = [...new Set(s.keywords.flatMap((k) => [k, normalizeAlias(k)]))].join(' | ');
      insSec.run(s.id, s.tool_id, s.lang, s.topic, s.title, kw, s.content, s.public_url);
      // Der Suchindex enthält gefalteten Text (siehe search/text.ts), die Tabelle sections den Originaltext.
      insFts.run(
        fold(s.title),
        fold(kw),
        fold(s.content),
        toolTerms.get(s.tool_id) ?? '',
        s.id,
        s.tool_id,
        s.lang,
        s.topic,
      );
      n++;
    }
    db.exec('COMMIT');

    const insMeta = db.prepare('INSERT INTO meta VALUES (?, ?)');
    insMeta.run('version', opts.version);
    insMeta.run('exported_at', new Date().toISOString());
    insMeta.run('includes_drafts', String(opts.includeDrafts === true));
    insMeta.run('overview_url_de', manifest.site.overview_url.de);
    insMeta.run('overview_url_en', manifest.site.overview_url.en);
    insMeta.run('contact_url_de', manifest.site.contact_url.de);
    insMeta.run('contact_url_en', manifest.site.contact_url.en);
    // Sperrliste für die Antwortprüfung im Chat-Server (keine Geheimnisse, nur Begriffe).
    insMeta.run('forbidden_terms', JSON.stringify(manifest.forbidden_terms));

    return { sections: n, tools: published.length, aliases: aliasCount, skipped };
  } finally {
    db.close();
  }
}
