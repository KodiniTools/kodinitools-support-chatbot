import type { Manifest, Section } from '../src/kb/schema.js';

export function manifest(over: Partial<Manifest> = {}): Manifest {
  return {
    schema_version: 1,
    site: {
      overview_url: { de: 'https://kodinitools.com/', en: 'https://kodinitools.com/?lang=en' },
      contact_url: {
        de: 'https://kodinitools.com/kontaktformular/',
        en: 'https://kodinitools.com/kontaktformular/?lang=en',
      },
    },
    excluded_tools: ['video-cutter'],
    forbidden_terms: ['pdf-editor-privat'],
    repos: [{ name: 'Demo-Repo', github: 'kodinitools/demo', branch: 'main' }],
    tools: [
      {
        tool_id: 'demo',
        published: true,
        name: { de: 'Demo-Werkzeug', en: 'Demo Tool' },
        repo: 'Demo-Repo',
        processing: 'browser',
        public_url: {
          de: 'https://kodinitools.com/demo/',
          en: 'https://kodinitools.com/demo/?lang=en',
        },
        aliases: ['demo', 'größenrechner'],
        allowed_files: ['src/limits.ts'],
        facts: [
          {
            id: 'demo.max_mb',
            description: 'Limit',
            expected: '100',
            repo_check: { repo: 'Demo-Repo', path: 'src/limits.ts', pattern: 'MAX = (\\d+)' },
          },
        ],
      },
    ],
    ...over,
  };
}

export function section(over: Partial<Section> = {}): Section {
  return {
    id: 'demo.technik.limits.de',
    tool_id: 'demo',
    lang: 'de',
    topic: 'technik',
    status: 'entwurf',
    title: 'Wie groß darf eine Datei sein?',
    keywords: ['größe', 'limit'],
    public_url: 'https://kodinitools.com/demo/',
    content: 'Dateien bis 100 MB werden direkt im Browser verarbeitet.',
    facts: ['demo.max_mb'],
    provenance: [{ repo: 'Demo-Repo', commit: 'abcdef1234', path: 'src/limits.ts' }],
    ...over,
  };
}
