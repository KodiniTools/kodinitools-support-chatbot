import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { exportSqlite } from '../src/export/sqlite.js';
import { loadKnowledgeBase } from '../src/kb/load.js';
import type { Section, Tool } from '../src/kb/schema.js';
import { runSearchEval, SearchQuestionsSchema } from '../src/search/eval.js';
import { KbIndex } from '../src/search/index.js';
import { fold, ftsQuery, queryTerms, stem } from '../src/search/text.js';
import { manifest, section } from './fixtures.js';

const dirs: string[] = [];
afterAll(async () => Promise.all(dirs.map((d) => rm(d, { recursive: true, force: true }))));

async function indexOf(tools: Tool[], sections: Section[]): Promise<KbIndex> {
  const dir = await mkdtemp(path.join(tmpdir(), 'kb-search-'));
  dirs.push(dir);
  const file = path.join(dir, 'kb.sqlite');
  await exportSqlite(file, manifest({ tools }), sections, { version: 't', includeDrafts: true });
  return KbIndex.open(file);
}

const base = manifest().tools[0]!;
const tool = (id: string, name: string, aliases: string[]): Tool => ({
  ...base,
  tool_id: id,
  name: { de: name, en: name },
  aliases,
  public_url: {
    de: `https://kodinitools.com/${id}/`,
    en: `https://kodinitools.com/${id}/?lang=en`,
  },
  facts: [],
});
const sec = (tool_id: string, slug: string, title: string, content: string): Section =>
  section({
    id: `${tool_id}.technik.${slug}.de`,
    tool_id,
    title,
    content,
    keywords: [],
    facts: [],
    public_url: `https://kodinitools.com/${tool_id}/`,
  });

describe('Textaufbereitung', () => {
  it('faltet Umlaute in beiden Schreibweisen gleich', () => {
    expect(new Set(['Größe', 'Groesse', 'Grösse', 'grosse'].map(fold))).toEqual(
      new Set(['grosse']),
    );
  });
  it('entfernt Stoppwörter und bildet Stämme', () => {
    expect(queryTerms('Wie groß darf meine Datei sein?', 'de')).toEqual([['gross'], ['datei']]);
    expect(stem('dateien', 'de')).toBe('datei');
    expect(stem('gross', 'de')).toBe('gross');
  });
  it('ignoriert ausgeschriebene Zahlwörter (sie sagen nichts über das Thema)', () => {
    expect(queryTerms('zwölf Dateien gleichzeitig', 'de')).toEqual([['datei'], ['gleichzeitig']]);
    expect(queryTerms('twelve files at once', 'en').flat()).not.toContain('twelve');
  });

  it('ergänzt Synonyme als gleichwertige Gruppe', () => {
    expect(queryTerms('Handy', 'de')).toEqual([['handy', 'smartphon', 'mobil', 'tablet']]);
  });
  it('neutralisiert FTS5-Syntax in der Anfrage', () => {
    expect(ftsQuery(['a"b', 'or'])).toBe('"ab" OR "or"');
    expect(ftsQuery([])).toBeNull();
  });
});

describe('KbIndex', () => {
  let index: KbIndex;
  beforeAll(async () => {
    index = await indexOf(
      [
        tool('startseite', 'Startseite', ['startseite', 'tools']),
        tool('musikplayer', 'Musikplayer', ['musikplayer']),
        tool('radio', 'Moderner Musikplayer', ['moderner musikplayer', 'radio']),
        tool('video', 'Videokonverter', ['videokonverter']),
        tool('bild', 'Bildkonverter', ['bildkonverter']),
      ],
      [
        sec(
          'startseite',
          'mobil',
          'Funktionieren die Tools mobil?',
          'Ja, alle Tools laufen auf Smartphone und Tablet.',
        ),
        sec(
          'musikplayer',
          'dateien',
          'Eigene Dateien abspielen',
          'Der Musikplayer spielt Ihre Dateien lokal ab.',
        ),
        sec('radio', 'hoeren', 'Radio hören', 'Schalten Sie das Radio ein und hören Sie live mit.'),
        sec(
          'video',
          'upload',
          'Werden Dateien hochgeladen?',
          'Ja, das Video wird hochgeladen und nach 15 Minuten gelöscht.',
        ),
        sec(
          'bild',
          'upload',
          'Werden Dateien hochgeladen?',
          'Ja, Bilder werden hochgeladen und sofort gelöscht.',
        ),
      ],
    );
  });
  afterAll(() => index.close());

  it('erkennt Tools, längster Alias gewinnt', () => {
    expect(index.detectTools('Wie nutze ich den modernen Musikplayer?')).toEqual(['musikplayer']);
    expect(index.detectTools('Moderner Musikplayer: geht das?')).toEqual(['radio']);
    expect(index.detectTools('Video-Konverter oder Bildkonverter?')).toEqual(['bild']);
  });

  it('antwortet für ein genanntes Tool', () => {
    const r = index.search('Werden beim Videokonverter Dateien hochgeladen?', { lang: 'de' });
    expect(r.kind).toBe('answer');
    if (r.kind === 'answer') expect(r.hits[0]?.id).toBe('video.technik.upload.de');
  });

  it('fragt nach, wenn ohne Tool mehrere Tools gleich gut passen', () => {
    const r = index.search('Werden meine Dateien hochgeladen?', { lang: 'de' });
    expect(r.kind).toBe('clarify');
    if (r.kind === 'clarify')
      expect(r.candidates.map((c) => c.tool_id).sort()).toEqual(['bild', 'video']);
  });

  it('nimmt auf einer Tool-Seite das Tool der Seite', () => {
    const r = index.search('Werden meine Dateien hochgeladen?', { lang: 'de', pageTool: 'bild' });
    expect(r.kind === 'answer' && r.tools[0]?.tool_id).toBe('bild');
  });

  it('beantwortet allgemeine Fragen über die Startseite', () => {
    const r = index.search('Gehen die Tools auch auf dem Handy?', { lang: 'de' });
    expect(r.kind === 'answer' && r.tools[0]?.tool_id).toBe('startseite');
  });

  it('liefert nur den Tool-Namen als Überblick', () => {
    const r = index.search('Videokonverter?', { lang: 'de' });
    expect(r.kind === 'answer' && r.hits.map((h) => h.id)).toEqual(['video.technik.upload.de']);
  });

  it('„Was kann der <Tool>?“ liefert den Überblick statt beliebiger Abschnitte mit dem Namen', async () => {
    const cutter = await indexOf(
      [
        {
          ...tool('schnitt', 'Audio-Schneider', [
            'audio-schneider',
            'audio cutter',
            'audioschneider',
            'an equalizer senden',
          ]),
          name: { de: 'Audio-Schneider', en: 'Audio Cutter' },
        },
      ],
      [
        sec('schnitt', 'oeffnen', 'Wie öffne ich den Audio-Schneider?', 'Audio-Schneider öffnen.'),
        sec(
          'schnitt',
          'weitergeben',
          'An Equalizer senden',
          'Übergibt den Ausschnitt an den Equalizer.',
        ),
        sec(
          'schnitt',
          'kosten',
          'Kostet der Audio-Schneider etwas?',
          'Der Audio-Schneider ist kostenlos.',
        ),
        section({
          id: 'schnitt.ueberblick.ueberblick.de',
          tool_id: 'schnitt',
          topic: 'ueberblick',
          title: 'Überblick',
          content:
            'Schneidet Audiodateien millisekundengenau, mit Fades und Lautstärke, im Browser.',
          keywords: [],
          facts: [],
          public_url: 'https://kodinitools.com/schnitt/',
        }),
      ],
    );
    for (const q of [
      'Was kann der Audio-Schneider?',
      'Audio-Schneider',
      'Was ist der Audio Cutter?',
      'Was kann der Audioschneider?',
    ]) {
      const r = cutter.search(q, { lang: 'de' });
      expect(r.kind === 'answer' && r.hits[0]?.id, q).toBe('schnitt.ueberblick.ueberblick.de');
    }
    // Sobald ein Suchbegriff über den Namen hinausgeht, entscheidet wie bisher die Suche.
    const open = cutter.search('Wie öffne ich den Audio-Schneider?', { lang: 'de' });
    expect(open.kind === 'answer' && open.hits[0]?.id).toBe('schnitt.technik.oeffnen.de');
    // Mehrwortige Aliase mit eigenen Begriffen sind ein Thema, kein Name.
    const send = cutter.search('Was macht An Equalizer senden?', { lang: 'de' });
    expect(send.kind === 'answer' && send.hits[0]?.id).toBe('schnitt.technik.weitergeben.de');
    const cost = cutter.search('Kostet der Audio-Schneider etwas?', { lang: 'de' });
    expect(cost.kind === 'answer' && cost.hits[0]?.id).toBe('schnitt.technik.kosten.de');
  });

  it('meldet keinen Treffer bei fremden Themen', () => {
    const r = index.search('Wie backe ich einen Apfelkuchen?', { lang: 'de' });
    expect(r).toEqual({
      kind: 'none',
      overview_url: 'https://kodinitools.com/',
      contact_url: 'https://kodinitools.com/kontaktformular/',
    });
  });
});

describe('Testfragen gegen die echte Wissensbasis', () => {
  it('besteht alle Fragen aus kb/search-questions.json', async () => {
    const kb = await loadKnowledgeBase(path.resolve('kb'));
    const { questions } = SearchQuestionsSchema.parse(
      JSON.parse(await readFile(path.resolve('kb/search-questions.json'), 'utf8')),
    );
    const index = await indexOf(kb.manifest.tools, kb.sections);
    try {
      const failed = runSearchEval(index, questions)
        .filter((r) => !r.ok)
        .map((r) => `${r.question.q}: ${r.problem}`);
      expect(failed).toEqual([]);
    } finally {
      index.close();
    }
    // Läuft über die ganze Wissensbasis und wächst mit jedem Tool: auf CI-Runnern
    // dauerte er schon knapp 6 s, die 5-s-Vorgabe von Vitest ist dafür zu knapp.
  }, 30_000);
});
