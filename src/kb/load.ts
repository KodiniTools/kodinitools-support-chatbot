import { createHash } from 'node:crypto';
import { readFile, readdir } from 'node:fs/promises';
import path from 'node:path';
import {
  ManifestSchema,
  SectionFileSchema,
  type Manifest,
  type Section,
  type SectionFile,
} from './schema.js';

export interface KnowledgeBase {
  manifest: Manifest;
  files: { file: string; data: SectionFile }[];
  sections: Section[];
}

export class KbLoadError extends Error {
  constructor(
    message: string,
    readonly file: string,
  ) {
    super(`${file}: ${message}`);
    this.name = 'KbLoadError';
  }
}

async function readJson(file: string): Promise<unknown> {
  const raw = await readFile(file, 'utf8');
  try {
    return JSON.parse(raw) as unknown;
  } catch (e) {
    throw new KbLoadError(`kein gültiges JSON (${(e as Error).message})`, file);
  }
}

export async function loadManifest(kbDir: string): Promise<Manifest> {
  const file = path.join(kbDir, 'sources.json');
  const parsed = ManifestSchema.safeParse(await readJson(file));
  if (!parsed.success) throw new KbLoadError(parsed.error.issues.map(fmtIssue).join('; '), file);
  return parsed.data;
}

export async function loadKnowledgeBase(kbDir: string): Promise<KnowledgeBase> {
  const manifest = await loadManifest(kbDir);
  const dir = path.join(kbDir, 'sections');
  const names = (await readdir(dir)).filter((n) => n.endsWith('.json')).sort();
  const files: KnowledgeBase['files'] = [];
  for (const name of names) {
    const file = path.join(dir, name);
    const parsed = SectionFileSchema.safeParse(await readJson(file));
    if (!parsed.success) throw new KbLoadError(parsed.error.issues.map(fmtIssue).join('; '), file);
    files.push({ file, data: parsed.data });
  }
  return { manifest, files, sections: files.flatMap((f) => f.data.sections) };
}

function fmtIssue(i: { path: (string | number)[]; message: string }): string {
  return `${i.path.join('.') || '(root)'}: ${i.message}`;
}

/** Hash über die Felder, die Besucher sehen. Ändert sich einer, verfällt die Freigabe. */
export function contentHash(
  s: Pick<Section, 'title' | 'keywords' | 'content' | 'public_url'>,
): string {
  return createHash('sha256')
    .update(JSON.stringify([s.title, s.keywords, s.content, s.public_url]))
    .digest('hex');
}

/** Freigegeben = Status freigegeben UND Freigabe-Hash passt zum aktuellen Text. */
export function isApproved(s: Section): boolean {
  return s.status === 'freigegeben' && s.approved?.hash === contentHash(s);
}
