import { describe, expect, it } from 'vitest';
import {
  checkLiveFacts,
  checkRepoFacts,
  extract,
  htmlToText,
  type Fetcher,
} from '../src/import/facts.js';
import type { RepoReader } from '../src/import/repo.js';
import { manifest } from './fixtures.js';

const reader = (files: Record<string, string>): RepoReader => ({
  headCommit: async () => 'abcdef1234567890',
  readText: async (_repo, file) => files[file] ?? null,
});

describe('extract', () => {
  it('liefert die erste Gruppe', () =>
    expect(extract('const MAX = 300 * 1024', 'MAX = (\\d+)')).toBe('300'));
  it('liefert null ohne Treffer', () => expect(extract('nichts', 'MAX = (\\d+)')).toBeNull());
});

describe('checkRepoFacts', () => {
  it('meldet ok, Abweichung und fehlende Datei', async () => {
    const m = manifest();
    expect((await checkRepoFacts(m, reader({ 'src/limits.ts': 'MAX = 100' })))[0]?.status).toBe(
      'ok',
    );
    const diff = (await checkRepoFacts(m, reader({ 'src/limits.ts': 'MAX = 250' })))[0];
    expect(diff).toMatchObject({ status: 'abweichung', expected: '100', actual: '250' });
    expect((await checkRepoFacts(m, reader({})))[0]?.status).toBe('nicht_gefunden');
  });
});

describe('checkLiveFacts', () => {
  const live = () => {
    const m = manifest();
    m.tools[0]!.facts[0]!.live_check = {
      url: 'https://kodinitools.com/demo/',
      pattern: 'bis (\\d+) MB',
    };
    return m;
  };
  const ok =
    (html: string): Fetcher =>
    async () => ({ ok: true, status: 200, text: async () => html });

  it('liest Werte aus dem HTML-Text', async () => {
    const r = await checkLiveFacts(live(), { fetcher: ok('<p>Dateien <b>bis 100 MB</b></p>') });
    expect(r[0]?.status).toBe('ok');
  });

  it('meldet HTTP-Fehler', async () => {
    const r = await checkLiveFacts(live(), {
      fetcher: async () => ({ ok: false, status: 503, text: async () => '' }),
    });
    expect(r[0]).toMatchObject({ status: 'fehler', detail: 'HTTP 503' });
  });

  it('bricht nach dem Zeitlimit ab', async () => {
    const hang: Fetcher = (_url, signal) =>
      new Promise((_, reject) =>
        signal.addEventListener('abort', () =>
          reject(Object.assign(new Error('aborted'), { name: 'AbortError' })),
        ),
      );
    const r = await checkLiveFacts(live(), { fetcher: hang, timeoutMs: 20 });
    expect(r[0]?.detail).toMatch(/Zeitüberschreitung/);
  });
});

describe('htmlToText', () => {
  it('entfernt Skripte und Tags', () => {
    expect(htmlToText('<script>alert(1)</script><h1>Titel</h1>&amp; mehr')).toBe('Titel & mehr');
  });
});
