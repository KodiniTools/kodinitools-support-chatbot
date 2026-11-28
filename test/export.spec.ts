import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { DatabaseSync } from 'node:sqlite';
import { afterAll, describe, expect, it } from 'vitest';
import { exportSqlite, normalizeAlias } from '../src/export/sqlite.js';
import { contentHash } from '../src/kb/load.js';
import { fold } from '../src/search/text.js';
import { manifest, section } from './fixtures.js';

const dirs: string[] = [];
afterAll(async () => Promise.all(dirs.map((d) => rm(d, { recursive: true, force: true }))));

async function exportTo(sections = [section()], includeDrafts = false) {
  const dir = await mkdtemp(path.join(tmpdir(), 'kb-'));
  dirs.push(dir);
  const file = path.join(dir, 'kb.sqlite');
  const res = await exportSqlite(file, manifest(), sections, { version: 'test', includeDrafts });
  return { res, db: new DatabaseSync(file, { readOnly: true }) };
}

describe('exportSqlite', () => {
  it('exportiert nur freigegebene Abschnitte', async () => {
    const draft = section();
    const ok = section({ id: 'demo.technik.limits.en', lang: 'en', status: 'freigegeben' });
    ok.approved = { hash: contentHash(ok), date: '2026-11-28', by: 'kodini' };
    const { res, db } = await exportTo([draft, ok]);
    expect(res.sections).toBe(1);
    expect(res.skipped).toEqual([draft.id]);
    db.close();
  });

  it('enthält keine internen Felder', async () => {
    const { db } = await exportTo([section()], true);
    const cols = (db.prepare('PRAGMA table_info(sections)').all() as { name: string }[]).map(
      (c) => c.name,
    );
    expect(cols).not.toContain('provenance');
    expect(cols).not.toContain('review_note');
    const dump = JSON.stringify(db.prepare('SELECT * FROM sections').all());
    expect(dump).not.toContain('Demo-Repo');
    expect(dump).not.toContain('src/limits.ts');
    db.close();
  });

  it('indexiert gefalteten Text, damit Größe/Groesse/Grosse gleich gefunden werden', async () => {
    const { db } = await exportTo([section()], true);
    const find = (q: string) =>
      db
        .prepare("SELECT id FROM sections_fts WHERE sections_fts MATCH ? AND lang = 'de'")
        .all(fold(q));
    for (const q of ['Größe', 'groesse', 'grosse']) expect(find(q)).toHaveLength(1);
    const title = db.prepare('SELECT title FROM sections').get() as { title: string };
    expect(title.title).toBe('Wie groß darf eine Datei sein?');
    const alias = db.prepare('SELECT tool_id FROM aliases WHERE alias = ?').get('groessenrechner');
    expect(alias).toEqual({ tool_id: 'demo' });
    db.close();
  });
});

describe('normalizeAlias', () => {
  it('vereinheitlicht Schreibweisen', () =>
    expect(normalizeAlias('Audio-Größe_Ü')).toBe('audio groesse ue'));
});
