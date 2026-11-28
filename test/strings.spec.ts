import { describe, expect, it } from 'vitest';
import { findQaPairs, flattenJson, flattenScript, pickRoot } from '../src/import/strings.js';

describe('flattenScript', () => {
  it('liest export default und verschachtelte Objekte, ohne Code auszuführen', () => {
    const src = `
      import x from './x'
      globalThis.__ran = true
      export default {
        title: 'Hallo',
        faq: { q1: 'Frage?', a1: 'Antwort ' + 'zusammengesetzt' },
        list: ['a', 'b'],
        fn: () => 'nicht übernommen',
        tpl: \`mit \${x} Platzhalter\`,
      } as const`;
    const m = flattenScript(src);
    expect(m.get('title')).toBe('Hallo');
    expect(m.get('faq.a1')).toBe('Antwort zusammengesetzt');
    expect(m.get('list.1')).toBe('b');
    expect(m.has('fn')).toBe(false);
    expect(m.has('tpl')).toBe(false);
    expect((globalThis as Record<string, unknown>).__ran).toBeUndefined();
  });

  it('trennt mehrere Sprachobjekte über den Variablennamen', () => {
    const m = flattenScript(`export const de = { a: 'Ja' }\nexport const en = { a: 'Yes' }`);
    expect(m.get('de.a')).toBe('Ja');
    expect(m.get('en.a')).toBe('Yes');
  });

  it('nummeriert oberste Arrays (z. B. getrennte Sprachlisten in Funktionen)', () => {
    const m = flattenScript(`const items = computed(() => lang === 'de'
      ? [{ question: 'Frage?', answer: 'Antwort auf Deutsch.' }]
      : [{ question: 'Question?', answer: 'Answer in English.' }])`);
    expect(pickRoot(m, 'arr0').get('0.question')).toBe('Frage?');
    expect(pickRoot(m, 'arr1').get('0.answer')).toBe('Answer in English.');
  });
});

describe('pickRoot', () => {
  it('nimmt den Teilbaum unter dem ersten passenden Segment', () => {
    const m = flattenJson(
      JSON.stringify({ s3: { de: { faq: { q1: 'X' } }, en: { faq: { q1: 'Y' } } } }),
    );
    expect([...pickRoot(m, 'de')]).toEqual([['faq.q1', 'X']]);
  });
});

describe('findQaPairs', () => {
  const pairs = (obj: unknown, filter?: (k: string) => boolean) =>
    findQaPairs(flattenJson(JSON.stringify(obj)), filter).map((p) => [p.key, p.answer]);

  it('erkennt gängige Schlüsselmuster', () => {
    expect(
      pairs({
        faq_q1: 'F1',
        faq_a1: 'A1',
        faq: {
          items: [{ question: 'F2', answer: 'A2' }],
          q3: { text: 'F3' },
          a3: { text: 'A3' },
          privacy: { q: 'F4', a: 'A4' },
        },
        faqQ5: 'F5',
        faqA5: 'A5',
        faq_q6_title: 'F6',
        faq_q6_text: 'A6',
      }),
    ).toEqual([
      ['faq_q1', 'A1'],
      ['faq.items.0.question', 'A2'],
      ['faq.q3.text', 'A3'],
      ['faq.privacy.q', 'A4'],
      ['faqQ5', 'A5'],
      ['faq_q6_title', 'A6'],
    ]);
  });

  it('ignoriert Schlüssel ohne „faq“ (Standardfilter)', () => {
    expect(pairs({ hero: { question: 'X', answer: 'Y' } })).toEqual([]);
    expect(pairs({ hero: { question: 'X', answer: 'Y' } }, () => true)).toHaveLength(1);
  });

  it('hängt Listenpunkte an Antworten an, die mit Doppelpunkt enden', () => {
    const [p] = findQaPairs(
      flattenJson(
        JSON.stringify({
          landingFaq6Question: 'Mobil?',
          landingFaq6Answer: 'Ja:',
          landingFaq6Item1: 'Touch',
          landingFaq6Item2: 'Responsiv',
          landingFaq7Item1: 'fremd',
        }),
      ),
    );
    expect(p?.answer).toBe('Ja:\n- Touch\n- Responsiv');
  });
});
