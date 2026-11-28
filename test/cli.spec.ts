import { execFile } from 'node:child_process';
import { cp, mkdtemp, readdir, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { promisify } from 'node:util';
import { afterAll, describe, expect, it } from 'vitest';

const run = promisify(execFile);
const root = path.resolve(import.meta.dirname, '..');

describe('kb import-texts', () => {
  let work = '';
  afterAll(async () => {
    if (work) await rm(work, { recursive: true, force: true });
  });

  it('lässt die Wissensbasis unverändert, wenn Quellen fehlen', async () => {
    work = await mkdtemp(path.join(tmpdir(), 'kb-cli-'));
    await cp(path.join(root, 'kb'), path.join(work, 'kb'), { recursive: true });
    const before = (await readdir(path.join(work, 'kb', 'sections'))).sort();

    const err = await run(
      path.join(root, 'node_modules/.bin/tsx'),
      [
        path.join(root, 'src/cli/kb.ts'),
        'import-texts',
        '--repos',
        path.join(work, 'gibt-es-nicht'),
      ],
      { cwd: work, env: { ...process.env, KB_DIR: path.join(work, 'kb') } },
    ).catch((e: { code?: number; stderr?: string }) => e);

    expect((err as { code?: number }).code).toBe(2);
    expect((err as { stderr?: string }).stderr).toMatch(/Wissensbasis nicht geändert/);
    expect((await readdir(path.join(work, 'kb', 'sections'))).sort()).toEqual(before);
  }, 30_000);
});
