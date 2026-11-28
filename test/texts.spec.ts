import { describe, expect, it } from 'vitest';
import { contentHash } from '../src/kb/load.js';
import type { Tool } from '../src/kb/schema.js';
import {
  blogParts,
  blogTool,
  htmlToBlocks,
  importTexts,
  reviewHints,
  sourceHash,
  splitContent,
  TextSourcesSchema,
  type TextReader,
} from '../src/import/texts.js';
import { manifest } from './fixtures.js';

const reader = (files: Record<string, string>): TextReader => ({
  headCommit: async () => 'abcdef1234567890',
  readText: async (_repo, file) => files[file] ?? null,
  listDir: async (_repo, dir) => {
    const names = Object.keys(files)
      .filter((f) => f.startsWith(`${dir}/`))
      .map((f) => f.slice(dir.length + 1));
    return names.length ? names : null;
  },
});

const tool = (over: Partial<Tool>): Tool => ({ ...manifest().tools[0]!, ...over });

describe('htmlToBlocks', () => {
  it('erhält Absätze, Listen und Tabellenzeilen und dekodiert Entities', () => {
    const t = htmlToBlocks(
      '<p>Gr&ouml;&szlig;e &amp; Format</p><ul><li>eins</li><li>zwei</li></ul><table><tr><td>A</td><td>B</td></tr></table><figure><img alt="x"><figcaption>weg</figcaption></figure>',
    );
    expect(t).toBe('Größe & Format\n- eins\n- zwei\nA | B');
  });
});

describe('splitContent', () => {
  it('teilt lange Texte an Absatzgrenzen', () => {
    const parts = splitContent(['a'.repeat(30), 'b'.repeat(30), 'c'.repeat(30)].join('\n'), 65);
    expect(parts).toHaveLength(2);
    expect(parts.every((p) => p.length <= 65)).toBe(true);
  });
});

describe('reviewHints', () => {
  it('meldet „nur im Browser“-Aussagen bei Server-Tools', () => {
    const server = tool({ processing: 'server', facts: [] });
    expect(reviewHints('Ihre Dateien werden nicht hochgeladen.', server)).toHaveLength(1);
    expect(reviewHints('Kein Bild verlässt Ihr Gerät.', server)).toHaveLength(1);
    expect(reviewHints('Your files never leave your device.', server)).toHaveLength(1);
    expect(reviewHints('Die Datei wird auf den Server hochgeladen.', server)).toEqual([]);
  });

  it('meldet nichts bei reinen Browser-Tools', () => {
    expect(reviewHints('Nichts wird hochgeladen, keine Daten.', tool({ facts: [] }))).toEqual([]);
  });

  it('meldet Größenangaben, die kein geprüfter Fakt belegt', () => {
    const t = tool({}); // Fakt demo.max_mb = 100
    expect(reviewHints('Dateien bis 100 MB.', t)).toEqual([]);
    expect(reviewHints('Dateien bis 250 MB.', t)[0]).toMatch(/250 MB/);
  });
});

describe('Blog', () => {
  const m = manifest();
  it('ordnet Artikel über den ersten Tool-Link zu', () => {
    expect(blogTool('<a href="https://kodinitools.com/demo/app">x</a>', m, 'startseite')).toBe(
      'demo',
    );
    expect(blogTool('<a href="https://kodinitools.com/anderes/">x</a>', m, 'startseite')).toBe(
      'startseite',
    );
  });
  it('zerlegt in Einleitung und Kapitel ohne Meta- und CTA-Blöcke', () => {
    const parts = blogParts(
      '<h1>T</h1><div class="blog-meta">Datum</div><p>Intro</p><h2>Kapitel</h2><p>Text</p><section class="blog-related">weg</section>',
    );
    expect(parts.map((p) => [p.title, htmlToBlocks(p.html)])).toEqual([
      [null, 'Intro'],
      ['Kapitel', 'Text'],
    ]);
  });
});

describe('importTexts', () => {
  const m = manifest({
    forbidden_terms: ['pdf-editor-privat', 'Video-Cutter'],
    tools: [
      ...manifest().tools,
      {
        ...manifest().tools[0]!,
        tool_id: 'startseite',
        name: { de: 'Startseite', en: 'Home' },
        aliases: ['startseite'],
        public_url: { de: 'https://kodinitools.com/', en: 'https://kodinitools.com/?lang=en' },
        facts: [],
      },
    ],
  });
  const files = {
    'de.json': JSON.stringify({
      faq: {
        q1: 'Wie groß darf eine Datei sein?',
        a1: 'Dateien bis 100 MB werden im Browser verarbeitet.',
        q2: 'Gibt es den Video-Cutter?',
        a2: 'Der Video-Cutter ist eine eigene Seite mit vielen Funktionen.',
        q3: 'Kurz?',
        a3: 'Zu kurz.',
      },
    }),
    'en.json': JSON.stringify({
      faq: {
        q1: 'How large may a file be?',
        a1: 'Files up to 100 MB are processed in the browser.',
      },
    }),
    'blog/de/demo-anleitung.html':
      '---\ntitle: "Demo"\nalternate: demo-guide\n---\n<h1>Demo-Anleitung</h1><p>Mit dem <a href="https://kodinitools.com/demo/">Demo-Werkzeug</a> geht es schnell und einfach.</p><h2>Schritte</h2><ol><li>Datei wählen und öffnen</li><li>Speichern und fertig</li></ol>',
    'blog/en/demo-guide.html':
      '---\ntitle: "Demo"\nalternate: demo-anleitung\n---\n<h1>Demo guide</h1><p>With the demo tool it is quick and very easy to do.</p>',
  };
  const sources = TextSourcesSchema.parse({
    schema_version: 1,
    blog: {
      repo: 'Home',
      dir: { de: 'blog/de', en: 'blog/en' },
      url: { de: 'https://kodinitools.com/blog/', en: 'https://kodinitools.com/en/blog/' },
    },
    faq: [
      { tool_id: 'demo', repo: 'Demo-Repo', de: { file: 'de.json' }, en: { file: 'en.json' } },
      { tool_id: 'demo', repo: 'Demo-Repo', de: { file: 'de.json' } },
    ],
  });

  it('übernimmt FAQ und Blog, verwirft Regelverstöße, kurze und doppelte Einträge', async () => {
    const r = await importTexts(m, sources, reader(files));
    const ids = r.sections.map((s) => s.id).sort();
    expect(ids).toEqual([
      'demo.anleitung.blog-demo-anleitung-1.de',
      'demo.anleitung.blog-demo-anleitung-1.en',
      'demo.anleitung.blog-demo-anleitung-2.de',
      'demo.faq.faq-q1.de',
      'demo.faq.faq-q1.en',
    ]);
    expect(r.dropped.map((d) => d.id)).toEqual(['demo.faq.faq-q2.de']);
    const steps = r.sections.find((s) => s.id === 'demo.anleitung.blog-demo-anleitung-2.de');
    expect(steps?.title).toBe('Demo-Anleitung: Schritte');
    expect(steps?.public_url).toBe('https://kodinitools.com/blog/demo-anleitung/');
    expect(steps?.content).toBe('- Datei wählen und öffnen\n- Speichern und fertig');
    expect(r.sections.every((s) => s.status === 'entwurf')).toBe(true);
  });

  it('behält Freigaben bei unverändertem Text und lässt sie bei Änderungen fallen', async () => {
    const first = await importTexts(m, sources, reader(files));
    const approved = first.sections.map((s) => ({
      ...s,
      status: 'freigegeben' as const,
      approved: { hash: contentHash(s), date: '2026-11-28', by: 'kodini' },
    }));
    const changed = {
      ...files,
      'en.json': JSON.stringify({
        faq: { q1: 'How large may a file be?', a1: 'Files up to 100 MB are processed locally.' },
      }),
    };
    const second = await importTexts(m, sources, reader(changed), approved);
    const de = second.sections.find((s) => s.id === 'demo.faq.faq-q1.de');
    const en = second.sections.find((s) => s.id === 'demo.faq.faq-q1.en');
    expect(de?.status).toBe('freigegeben');
    expect(de?.approved).toBeDefined();
    expect(en?.status).toBe('entwurf');
    expect(en?.approved).toBeUndefined();
  });

  it('meldet fehlende Quellen und beachtet die skip-Liste', async () => {
    const r = await importTexts(
      m,
      {
        ...sources,
        skip: ['demo.faq.faq-q1'],
        faq: [...sources.faq, { ...sources.faq[1]!, de: { file: 'fehlt.json' } }],
      },
      reader(files),
    );
    expect(r.missing).toEqual(['Demo-Repo/fehlt.json']);
    expect(r.sections.some((s) => s.id.startsWith('demo.faq.faq-q1'))).toBe(false);
  });

  it('wendet Code-Prüfungen an: Korrektur ersetzt den Text, geänderte Quelle wird gemeldet', async () => {
    const original = 'Dateien bis 100 MB werden im Browser verarbeitet.';
    const checked = {
      ...sources,
      checked: [
        {
          id: 'demo.faq.faq-q1.de',
          verdict: 'korrigiert' as const,
          reason: 'Code: Server',
          source_hash: sourceHash(original),
          content: 'Dateien bis 100 MB werden auf dem Server verarbeitet.',
        },
        {
          id: 'demo.faq.faq-q1.en',
          verdict: 'ok' as const,
          reason: 'stimmt',
          source_hash: '000000000000',
        },
        { id: 'demo.faq.weg.de', verdict: 'ok' as const, reason: 'x', source_hash: '000000000000' },
      ],
    };
    const r = await importTexts(m, checked, reader(files));
    const de = r.sections.find((s) => s.id === 'demo.faq.faq-q1.de');
    const en = r.sections.find((s) => s.id === 'demo.faq.faq-q1.en');
    expect(de?.content).toBe('Dateien bis 100 MB werden auf dem Server verarbeitet.');
    expect(de?.review_note).toBeUndefined();
    expect(r.contradictions).toEqual([
      {
        id: 'demo.faq.faq-q1.de',
        title: 'Wie groß darf eine Datei sein?',
        reason: 'Code: Server',
        stale: false,
      },
    ]);
    expect(en?.review_note).toMatch(/geändert/);
    expect(r.unusedChecks).toEqual(['demo.faq.weg.de']);
  });
});
