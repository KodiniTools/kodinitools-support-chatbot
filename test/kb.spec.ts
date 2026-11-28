import path from 'node:path';
import { describe, expect, it } from 'vitest';
import { loadKnowledgeBase } from '../src/kb/load.js';
import { checkKnowledgeBase } from '../src/kb/rules.js';

describe('Wissensbasis im Repo', async () => {
  const kb = await loadKnowledgeBase(path.resolve('kb'));

  it('besteht die Regelprüfung ohne Fehler', () => {
    const errors = checkKnowledgeBase(kb.manifest, kb.sections).filter(
      (f) => f.severity === 'fehler',
    );
    expect(errors).toEqual([]);
  });

  it('erwähnt den Video-Cutter nirgends', () => {
    const text = JSON.stringify(
      kb.sections.map((s) => [s.title, s.content, s.keywords]),
    ).toLowerCase();
    expect(text).not.toMatch(/video-cutter|video cutter|video schneiden/);
  });

  it('hat zu jedem von Hand gepflegten deutschen Abschnitt einen englischen', () => {
    // Importierte Texte (*.import.json) folgen den Quellen; dort fehlt manchmal eine Sprache.
    const manual = kb.files
      .filter((f) => !f.file.endsWith('.import.json'))
      .flatMap((f) => f.data.sections);
    const ids = new Set(manual.map((s) => s.id));
    for (const s of manual.filter((x) => x.lang === 'de'))
      expect(ids).toContain(s.id.replace(/\.de$/, '.en'));
  });

  it('enthält keine Admin-Funktionen und keine persönlichen Namen', () => {
    const text = JSON.stringify(kb.sections.map((s) => [s.title, s.content, s.keywords]));
    expect(text).not.toMatch(/administrator|admin-bereich|adminbereich|Ramic/i);
  });

  it('deckt alle veröffentlichten Tools ab', () => {
    const tools = new Set(kb.sections.map((s) => s.tool_id));
    for (const t of kb.manifest.tools.filter((x) => x.published))
      expect(tools).toContain(t.tool_id);
  });
});
