/**
 * Suche in der exportierten Wissensbasis (kb.sqlite, nur Lesezugriff).
 *
 * Ablauf:
 * 1. Tool-Erkennung über Aliase (längster Treffer gewinnt).
 * 2. Volltextsuche (FTS5, BM25) – eingeschränkt auf erkannte Tools, sonst auf das Tool der
 *    aktuellen Seite plus Startseite, sonst über alle Tools.
 * 3. Liegen ohne erkanntes Tool mehrere Tools fast gleichauf, liefert die Suche eine Rückfrage
 *    statt einer Antwort (`clarify`).
 */
import { DatabaseSync } from 'node:sqlite';
import { normalizeAlias } from '../export/sqlite.js';
import type { Lang, Processing, Topic } from '../kb/schema.js';
import { ftsQuery, queryTerms, words } from './text.js';

export const HOME_TOOL = 'startseite';

export interface ToolInfo {
  tool_id: string;
  name: string;
  url: string;
  processing: Processing | null;
}

export interface Hit {
  id: string;
  tool_id: string;
  topic: Topic;
  title: string;
  content: string;
  public_url: string;
  /** Höher = besser (negierter BM25-Wert). */
  score: number;
}

export type SearchResult =
  | { kind: 'answer'; tools: ToolInfo[]; hits: Hit[] }
  | { kind: 'clarify'; candidates: ToolInfo[] }
  | { kind: 'none'; overview_url: string; contact_url: string };

export interface SearchOptions {
  lang: Lang;
  /** tool_id der Seite, auf der das Widget läuft. */
  pageTool?: string | undefined;
  /** Höchstzahl der Treffer in einer Antwort (Standard 4). */
  limit?: number;
  /** Ab diesem Anteil am besten Wert gilt ein zweites Tool als gleichauf (Standard 0.75). */
  ambiguityRatio?: number;
}

/** Umfang der geladenen Exportdatei (für die Verwaltungsseite). */
export interface KbStats {
  sections: number;
  /** Abschnitte je Sprache, z. B. { de: 394, en: 394 }. */
  byLang: Record<string, number>;
  tools: number;
  /** ISO-Zeitpunkt des Exports, falls in der Datei vermerkt. */
  exportedAt: string | null;
}

interface AliasEntry {
  tokens: string[];
  tool_id: string;
}

interface ToolRow {
  tool_id: string;
  name_de: string;
  name_en: string;
  processing: Processing | null;
  url_de: string;
  url_en: string;
}

interface RawHit {
  id: string;
  tool_id: string;
  score: number;
  /** Anteil der Suchbegriffe, die der Abschnitt enthält (0..1). */
  coverage: number;
}

/** Mindestanteil der Suchbegriffe im besten Treffer, sonst gilt die Frage als ohne Treffer. */
const MIN_COVERAGE = 0.5;

/** Mindestanteil des besten Treffers eines Tools am besten Treffer des führenden Tools für eine Rückfrage. */
const MIN_BEST_HIT_RATIO = 0.88;

/** Bevorzugte Themen, wenn die Anfrage nur aus dem Tool-Namen besteht. */
const OVERVIEW_TOPICS: Topic[] = [
  'ueberblick',
  'technik',
  'bedienung',
  'faq',
  'anleitung',
  'fehler',
];

export class KbIndex {
  private readonly db: DatabaseSync;
  private readonly aliases: AliasEntry[];
  private readonly tools: Map<string, ToolRow>;
  private readonly meta: Map<string, string>;

  private constructor(db: DatabaseSync) {
    this.db = db;
    this.tools = new Map(
      (db.prepare('SELECT * FROM tools').all() as unknown as ToolRow[]).map((t) => [t.tool_id, t]),
    );
    this.aliases = (
      db.prepare('SELECT alias, tool_id FROM aliases').all() as { alias: string; tool_id: string }[]
    )
      .map((a) => ({ tokens: words(normalizeAlias(a.alias)), tool_id: a.tool_id }))
      .filter((a) => a.tokens.length > 0);
    this.meta = new Map(
      (db.prepare('SELECT key, value FROM meta').all() as { key: string; value: string }[]).map(
        (m) => [m.key, m.value],
      ),
    );
  }

  static open(file: string): KbIndex {
    return new KbIndex(new DatabaseSync(file, { readOnly: true }));
  }

  close(): void {
    this.db.close();
  }

  /** Wert aus der meta-Tabelle der Exportdatei (z. B. version, forbidden_terms). */
  metaValue(key: string): string | undefined {
    return this.meta.get(key);
  }

  /** Zählt die Abschnitte der geöffneten Datei (kein fest hinterlegter Wert). */
  stats(): KbStats {
    const rows = this.db
      .prepare('SELECT lang, COUNT(*) AS n FROM sections GROUP BY lang ORDER BY lang')
      .all() as { lang: string; n: number }[];
    const byLang: Record<string, number> = {};
    for (const r of rows) byLang[r.lang] = Number(r.n);
    return {
      sections: Object.values(byLang).reduce((a, b) => a + b, 0),
      byLang,
      tools: this.tools.size,
      exportedAt: this.meta.get('exported_at') ?? null,
    };
  }

  toolInfo(toolId: string, lang: Lang): ToolInfo | null {
    const t = this.tools.get(toolId);
    if (!t) return null;
    return {
      tool_id: t.tool_id,
      name: lang === 'de' ? t.name_de : t.name_en,
      url: lang === 'de' ? t.url_de : t.url_en,
      processing: t.processing,
    };
  }

  /**
   * Ordnet einen Seitenhinweis einem Tool zu: entweder eine tool_id oder der erste Pfadteil der
   * Tool-Adresse (`mp3konverter` für https://kodinitools.com/mp3konverter/). Unbekanntes ergibt
   * undefined.
   */
  resolvePageTool(hint: string | undefined): string | undefined {
    if (!hint) return undefined;
    if (this.tools.has(hint)) return hint;
    for (const t of this.tools.values()) {
      for (const url of [t.url_de, t.url_en]) {
        try {
          if (new URL(url).pathname.split('/')[1] === hint) return t.tool_id;
        } catch {
          // ungültige Adresse im Manifest: kein Treffer
        }
      }
    }
    return undefined;
  }

  /**
   * Erkennt Tools, die in der Anfrage genannt werden. Überlappen sich Aliase, gewinnt der längere
   * („moderner musikplayer“ vor „musikplayer“). Gleich lange, überlappende Treffer verschiedener
   * Tools bleiben beide erhalten.
   */
  detectTools(query: string): string[] {
    return [...new Set(this.aliasMatches(query).map((m) => m.tool_id))];
  }

  /** Alias-Treffer in der Anfrage (längster gewinnt), mit den getroffenen Wörtern. */
  private aliasMatches(query: string): { tool_id: string; tokens: string[] }[] {
    const q = words(normalizeAlias(query));
    const found: { start: number; end: number; tool_id: string; tokens: string[] }[] = [];
    for (const a of this.aliases) {
      const n = a.tokens.length;
      for (let i = 0; i + n <= q.length; i++) {
        if (a.tokens.every((tok, j) => q[i + j] === tok)) {
          found.push({ start: i, end: i + n, tool_id: a.tool_id, tokens: a.tokens });
        }
      }
    }
    return found
      .filter(
        (m) =>
          !found.some(
            (o) => o.end - o.start > m.end - m.start && o.start <= m.start && o.end >= m.end,
          ),
      )
      .filter((m) => this.tools.has(m.tool_id));
  }

  /**
   * true, wenn die Anfrage außer dem Namen des genannten Tools keinen Suchbegriff enthält
   * („Was kann der Audio-Schneider?“). Die Namenswörter passen auf jeden Abschnitt, der das Tool
   * nennt, und sagen nichts über das Thema: Dann ist der Überblick die richtige Antwort.
   * Als Namenswörter gelten die Wörter aus Name (DE/EN) und tool_id sowie getroffene Aliase aus
   * einem Wort („audioschneider“). Mehrwortige Aliase mit eigenen Begriffen („audio kürzen“,
   * „an normalisierer senden“) beschreiben ein Thema und gehen weiter in die Suche.
   */
  private onlyToolName(query: string, terms: string[][], lang: Lang, named: string[]): boolean {
    const nameTerms = new Set<string>();
    const addTerms = (text: string): void => {
      for (const l of [lang, 'de', 'en'] as const)
        for (const [term] of queryTerms(normalizeAlias(text), l)) if (term) nameTerms.add(term);
      for (const [term] of queryTerms(text, lang)) if (term) nameTerms.add(term);
    };
    for (const id of named) {
      const t = this.tools.get(id);
      if (t) [t.name_de, t.name_en, t.tool_id].forEach(addTerms);
    }
    for (const m of this.aliasMatches(query)) {
      const [only, ...rest] = m.tokens;
      if (named.includes(m.tool_id) && only && !rest.length) addTerms(only);
    }
    return terms.every(([term]) => term !== undefined && nameTerms.has(term));
  }

  search(query: string, opts: SearchOptions): SearchResult {
    const { lang } = opts;
    const limit = opts.limit ?? 4;
    const ratio = opts.ambiguityRatio ?? 0.75;
    const detected = this.detectTools(query);
    const named = detected.filter((t) => t !== HOME_TOOL);
    const terms = queryTerms(query, lang);

    // Nur der Tool-Name („Videokonverter?“): Überblick zum Tool.
    if (!ftsQuery(terms.flat())) {
      if (!named.length) return this.none(lang);
      return this.answer(lang, named, this.overview(named, lang, limit));
    }

    if (named.length) {
      if (this.onlyToolName(query, terms, lang, named))
        return this.answer(lang, named, this.overview(named, lang, limit));
      const raw = this.match(terms, lang, named);
      if (!raw.length) return this.answer(lang, named, this.overview(named, lang, limit));
      return this.answer(lang, named, this.hits(this.perTool(raw, named, limit)));
    }

    // Allgemein formuliert („die Tools“, „KodiniTools“): zuerst die Startseite fragen.
    if (detected.includes(HOME_TOOL)) {
      const raw = this.match(terms, lang, [HOME_TOOL]);
      if (raw.some((h) => h.coverage >= MIN_COVERAGE))
        return this.answer(lang, [HOME_TOOL], this.hits(raw.slice(0, limit)));
    }

    const page = opts.pageTool && opts.pageTool !== HOME_TOOL ? opts.pageTool : null;
    if (page && this.tools.has(page)) {
      const raw = this.match(terms, lang, [page, HOME_TOOL]);
      if (raw.some((h) => h.coverage >= MIN_COVERAGE))
        return this.fromRanked(raw, lang, limit, ratio, page);
    }

    const raw = this.match(terms, lang, null);
    // Kein Treffer, der mindestens die Hälfte der Suchbegriffe enthält: Frage passt nicht zu KodiniTools.
    if (!raw.some((h) => h.coverage >= MIN_COVERAGE)) return this.none(lang);
    return this.fromRanked(raw, lang, limit, ratio, null);
  }

  /** Wertet eine Trefferliste aus: Antwort für ein Tool oder Rückfrage bei Gleichstand. */
  private fromRanked(
    raw: RawHit[],
    lang: Lang,
    limit: number,
    ratio: number,
    page: string | null,
  ): SearchResult {
    // Tool-Wert = Summe der drei besten Treffer: Ein Tool mit mehreren passenden Abschnitten
    // schlägt ein Tool mit einem zufälligen Einzeltreffer.
    const perTool = new Map<string, number[]>();
    for (const h of raw) perTool.set(h.tool_id, [...(perTool.get(h.tool_id) ?? []), h.score]);
    const best = new Map(
      [...perTool].map(([t, scores]) => [t, scores.slice(0, 3).reduce((a, b) => a + b, 0)]),
    );
    const ranked = [...best.entries()].sort((a, b) => b[1] - a[1]);
    const top = ranked[0];
    if (!top) return this.none(lang);
    const [topTool, topScore] = top;

    if (page) {
      // Auf einer Tool-Seite gilt die Frage dem Tool, sobald es einen ausreichend passenden
      // Abschnitt hat; sonst antwortet die Startseite.
      const own = raw.filter((h) => h.tool_id === page && h.coverage >= MIN_COVERAGE);
      const tool = own.length ? page : topTool;
      return this.answer(
        lang,
        [tool],
        this.hits(raw.filter((h) => h.tool_id === tool).slice(0, limit)),
      );
    }

    if (topTool !== HOME_TOOL) {
      // Rückfrage nur, wenn auch der beste Einzeltreffer des anderen Tools nah am besten Treffer
      // des führenden Tools liegt. Sonst genügen mehrere mittelmäßige Treffer, um einen klar
      // passenden Abschnitt in eine Rückfrage zu ziehen.
      const topBest = perTool.get(topTool)?.[0] ?? 0;
      const close = ranked
        .filter(
          ([t, s]) =>
            t !== HOME_TOOL &&
            s >= ratio * topScore &&
            (perTool.get(t)?.[0] ?? 0) >= MIN_BEST_HIT_RATIO * topBest,
        )
        .map(([t]) => t);
      if (close.length >= 2) {
        return {
          kind: 'clarify',
          candidates: close
            .slice(0, 4)
            .map((t) => this.toolInfo(t, lang))
            .filter((t): t is ToolInfo => t !== null),
        };
      }
    }
    return this.answer(
      lang,
      [topTool],
      this.hits(raw.filter((h) => h.tool_id === topTool).slice(0, limit)),
    );
  }

  /**
   * Volltextsuche mit Abdeckung: Der BM25-Wert wird mit dem Quadrat des Anteils der Suchbegriffe
   * gewichtet, die ein Abschnitt enthält. So zählt ein Abschnitt mit allen Begriffen mehr als einer,
   * der nur ein häufiges Wort sehr oft enthält.
   */
  private match(terms: string[][], lang: Lang, toolIds: string[] | null): RawHit[] {
    const fts = ftsQuery(terms.flat());
    if (!fts) return [];
    const filter = toolIds ? ` AND tool_id IN (${toolIds.map(() => '?').join(', ')})` : '';
    const args = toolIds ?? [];
    const rows = this.db
      .prepare(
        `SELECT id, tool_id, -bm25(sections_fts, 5.0, 3.0, 1.0, 4.0) AS score FROM sections_fts
         WHERE sections_fts MATCH ? AND lang = ?${filter} ORDER BY score DESC LIMIT 60`,
      )
      .all(fts, lang, ...args) as unknown as Omit<RawHit, 'coverage'>[];
    if (!rows.length) return [];
    // Abdeckung nach Seltenheit gewichtet (IDF): „video“ zählt mehr als „mehrere“.
    const total = this.sectionCount(lang);
    const weight = new Map<string, number>();
    const termQuery = this.db.prepare(
      `SELECT id FROM sections_fts WHERE sections_fts MATCH ? AND lang = ?${filter}`,
    );
    const dfQuery = this.db.prepare(
      'SELECT count(*) AS n FROM sections_fts WHERE sections_fts MATCH ? AND lang = ?',
    );
    let sum = 0;
    for (const term of terms) {
      const q = ftsQuery(term);
      if (!q) continue;
      const df = (dfQuery.get(q, lang) as { n: number }).n;
      const idf = Math.log(1 + total / (1 + df));
      sum += idf;
      for (const r of termQuery.all(q, lang, ...args) as { id: string }[])
        weight.set(r.id, (weight.get(r.id) ?? 0) + idf);
    }
    return rows
      .map((r) => {
        const coverage = sum > 0 ? (weight.get(r.id) ?? 0) / sum : 0;
        return { ...r, coverage, score: r.score * coverage * coverage };
      })
      .sort((a, b) => b.score - a.score);
  }

  private readonly counts = new Map<Lang, number>();
  private sectionCount(lang: Lang): number {
    let n = this.counts.get(lang);
    if (n === undefined) {
      n = (
        this.db.prepare('SELECT count(*) AS n FROM sections WHERE lang = ?').get(lang) as {
          n: number;
        }
      ).n;
      this.counts.set(lang, n);
    }
    return n;
  }

  /** Bei mehreren genannten Tools: die besten Treffer je Tool, abwechselnd. */
  private perTool(raw: RawHit[], toolIds: string[], limit: number): RawHit[] {
    if (toolIds.length === 1) return raw.slice(0, limit);
    const per = Math.max(1, Math.floor(limit / toolIds.length));
    return toolIds.flatMap((t) => raw.filter((h) => h.tool_id === t).slice(0, per));
  }

  private overview(toolIds: string[], lang: Lang, limit: number): Hit[] {
    const per = Math.max(1, Math.floor(limit / toolIds.length));
    const rows = this.db
      .prepare(
        `SELECT id, tool_id, topic, title, content, public_url FROM sections
         WHERE lang = ? AND tool_id IN (${toolIds.map(() => '?').join(', ')})`,
      )
      .all(lang, ...toolIds) as unknown as Omit<Hit, 'score'>[];
    const order = (t: Topic): number => OVERVIEW_TOPICS.indexOf(t);
    return toolIds.flatMap((t) =>
      rows
        .filter((r) => r.tool_id === t)
        .sort((a, b) => order(a.topic) - order(b.topic) || a.id.localeCompare(b.id))
        .slice(0, per)
        .map((r) => ({ ...r, score: 0 })),
    );
  }

  private hits(raw: RawHit[]): Hit[] {
    if (!raw.length) return [];
    const rows = this.db
      .prepare(
        `SELECT id, tool_id, topic, title, content, public_url FROM sections WHERE id IN (${raw
          .map(() => '?')
          .join(', ')})`,
      )
      .all(...raw.map((r) => r.id)) as unknown as Omit<Hit, 'score'>[];
    const byId = new Map(rows.map((r) => [r.id, r]));
    return raw.flatMap((r) => {
      const row = byId.get(r.id);
      return row ? [{ ...row, score: r.score }] : [];
    });
  }

  private answer(lang: Lang, toolIds: string[], hits: Hit[]): SearchResult {
    if (!hits.length) return this.none(lang);
    const tools = toolIds
      .map((t) => this.toolInfo(t, lang))
      .filter((t): t is ToolInfo => t !== null);
    return { kind: 'answer', tools, hits };
  }

  private none(lang: Lang): SearchResult {
    return {
      kind: 'none',
      overview_url: this.meta.get(`overview_url_${lang}`) ?? '',
      contact_url: this.meta.get(`contact_url_${lang}`) ?? '',
    };
  }
}
