/**
 * Lesender Zugriff auf lokale Klone der Tool-Repos.
 * Das Importwerkzeug schreibt nie in die Repos und baut nichts.
 */
import { execFile } from 'node:child_process';
import { createHash } from 'node:crypto';
import { readFile, readdir } from 'node:fs/promises';
import path from 'node:path';
import { promisify } from 'node:util';

const exec = promisify(execFile);

export interface RepoReader {
  /** Commit-Hash (HEAD) des lokalen Klons oder null, wenn nicht vorhanden. */
  headCommit(repo: string): Promise<string | null>;
  /** Dateiinhalt oder null, wenn die Datei fehlt. */
  readText(repo: string, file: string): Promise<string | null>;
}

export interface LocalRepoReader extends RepoReader {
  /** Dateinamen eines Verzeichnisses oder null, wenn es fehlt. */
  listDir(repo: string, dir: string): Promise<string[] | null>;
}

/** Liest aus `<reposDir>/<repoName>/…`. Pfade außerhalb des Repos werden abgelehnt. */
export function localRepoReader(reposDir: string): LocalRepoReader {
  const resolveInRepo = (repo: string, file: string): string => {
    const root = path.resolve(reposDir, repo);
    const full = path.resolve(root, file);
    if (!full.startsWith(root + path.sep)) throw new Error(`Pfad verlässt das Repo: ${file}`);
    return full;
  };
  return {
    async headCommit(repo) {
      try {
        const { stdout } = await exec(
          'git',
          ['-C', path.resolve(reposDir, repo), 'rev-parse', 'HEAD'],
          {
            timeout: 10_000,
          },
        );
        return stdout.trim() || null;
      } catch {
        return null;
      }
    },
    async listDir(repo, dir) {
      try {
        return await readdir(resolveInRepo(repo, dir));
      } catch (e) {
        if ((e as NodeJS.ErrnoException).code === 'ENOENT') return null;
        throw e;
      }
    },
    async readText(repo, file) {
      try {
        return await readFile(resolveInRepo(repo, file), 'utf8');
      } catch (e) {
        if ((e as NodeJS.ErrnoException).code === 'ENOENT') return null;
        throw e;
      }
    },
  };
}

export function sha256(text: string): string {
  return createHash('sha256').update(text).digest('hex');
}
