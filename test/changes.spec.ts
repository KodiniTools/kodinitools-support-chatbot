import { describe, expect, it } from 'vitest';
import { snapshot } from '../src/import/changes.js';
import type { RepoReader } from '../src/import/repo.js';
import { manifest } from './fixtures.js';

const reader = (content: string | null): RepoReader => ({
  headCommit: async () => 'abcdef1234',
  readText: async () => content,
});

describe('snapshot', () => {
  it('erkennt neu, unverändert, geändert und entfernt', async () => {
    const m = manifest();
    const first = await snapshot(m, reader('MAX = 100'));
    expect(first.changesFor({})[0]?.kind).toBe('neu');
    expect((await snapshot(m, reader('MAX = 100'))).changesFor(first.state)[0]?.kind).toBe(
      'unverändert',
    );
    expect((await snapshot(m, reader('MAX = 200'))).changesFor(first.state)[0]?.kind).toBe(
      'geändert',
    );
    expect((await snapshot(m, reader(null))).changesFor(first.state)[0]?.kind).toBe('entfernt');
  });
});
