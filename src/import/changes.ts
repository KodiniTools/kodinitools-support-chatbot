/**
 * Änderungserkennung: Commit und Datei-Hash je erlaubter Quelldatei.
 * Der Zustand liegt in kb/.state/import-state.json (nicht im Repo).
 */
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import path from 'node:path';
import type { Manifest } from '../kb/schema.js';
import { sha256, type RepoReader } from './repo.js';

export interface SourceState {
  commit: string | null;
  hash: string | null;
}
export type ImportState = Record<string, SourceState>; // Schlüssel: "<repo>:<path>"

export interface SourceChange {
  tool: string;
  repo: string;
  path: string;
  kind: 'neu' | 'geändert' | 'entfernt' | 'unverändert';
  commit: string | null;
}

export async function snapshot(
  manifest: Manifest,
  reader: RepoReader,
): Promise<{ state: ImportState; changesFor: (prev: ImportState) => SourceChange[] }> {
  const state: ImportState = {};
  const entries: { tool: string; repo: string; path: string }[] = [];
  const commits = new Map<string, string | null>();

  for (const t of manifest.tools) {
    if (!t.repo) continue;
    if (!commits.has(t.repo)) commits.set(t.repo, await reader.headCommit(t.repo));
    for (const p of t.allowed_files) {
      const text = await reader.readText(t.repo, p);
      state[`${t.repo}:${p}`] = {
        commit: commits.get(t.repo) ?? null,
        hash: text === null ? null : sha256(text),
      };
      entries.push({ tool: t.tool_id, repo: t.repo, path: p });
    }
  }

  const changesFor = (prev: ImportState): SourceChange[] =>
    entries.map(({ tool, repo, path: p }) => {
      const key = `${repo}:${p}`;
      const now = state[key];
      const before = prev[key];
      const commit = now?.commit ?? null;
      if (!now || now.hash === null) return { tool, repo, path: p, kind: 'entfernt', commit };
      if (!before || before.hash === null) return { tool, repo, path: p, kind: 'neu', commit };
      return {
        tool,
        repo,
        path: p,
        kind: before.hash === now.hash ? 'unverändert' : 'geändert',
        commit,
      };
    });

  return { state, changesFor };
}

export async function readState(file: string): Promise<ImportState> {
  try {
    return JSON.parse(await readFile(file, 'utf8')) as ImportState;
  } catch (e) {
    if ((e as NodeJS.ErrnoException).code === 'ENOENT') return {};
    throw e;
  }
}

export async function writeState(file: string, state: ImportState): Promise<void> {
  await mkdir(path.dirname(file), { recursive: true });
  await writeFile(file, JSON.stringify(state, null, 2) + '\n', 'utf8');
}
