import { describe, expect, it } from 'vitest';
import { contentHash, isApproved } from '../src/kb/load.js';
import { checkKnowledgeBase } from '../src/kb/rules.js';
import { manifest, section } from './fixtures.js';

const errorsOf = (s = section(), m = manifest()) =>
  checkKnowledgeBase(m, [s]).filter((f) => f.severity === 'fehler');

describe('checkKnowledgeBase', () => {
  it('akzeptiert einen sauberen Abschnitt', () => {
    expect(errorsOf()).toEqual([]);
  });

  it.each([
    ['Serverpfad', 'Liegt unter /var/www/kodinitools.com/demo.'],
    ['lokale Adresse', 'Läuft auf localhost.'],
    ['Port', 'Erreichbar unter Port :9017 intern.'],
    ['Quellcode-Pfad', 'Siehe src/stores/audio.ts für Details.'],
    ['Repo-Link', 'Code auf github.com/kodinitools/demo ansehen.'],
    ['Zugangsdaten', 'Der api_key steht in der Konfiguration.'],
    ['Infrastruktur', 'Der Dienst läuft unter pm2 im Hintergrund.'],
    ['interner API-Pfad', 'Upload geht an /api/convert und zurück.'],
    ['E-Mail', 'Schreiben Sie an jemand@example.com bitte.'],
    ['externer Link', 'Mehr dazu auf https://example.com/hilfe hier.'],
    ['verbotener Begriff', 'Die Variante pdf-editor-privat kann mehr.'],
    ['Repo-Name', 'Das Demo-Repo hat ein Limit von 100 MB.'],
  ])('meldet %s', (_why, content) => {
    expect(errorsOf(section({ content }))).not.toEqual([]);
  });

  it('erlaubt Größenangaben mit Doppelpunkt-Zahlen wie Zeitangaben nicht als Port', () => {
    expect(
      errorsOf(
        section({ content: 'Start und Ende als Zeit eingeben, etwa 1:30.500 bis 2:00.000.' }),
      ),
    ).toEqual([]);
  });

  it('erlaubt „passwortgeschützte“ Archive', () => {
    expect(
      errorsOf(section({ content: 'Passwortgeschützte ZIP-Dateien werden nicht unterstützt.' })),
    ).toEqual([]);
  });

  it('lehnt Abschnitte zu ausgeschlossenen Tools ab', () => {
    const m = manifest();
    const s = section({ id: 'video-cutter.technik.x.de', tool_id: 'video-cutter' });
    expect(
      checkKnowledgeBase(m, [s])
        .map((f) => f.message)
        .join(),
    ).toMatch(/ausgeschlossen/);
  });

  it('lehnt unbekannte Fakten und falsche IDs ab', () => {
    expect(errorsOf(section({ facts: ['demo.gibtsnicht'] }))).toHaveLength(1);
    expect(errorsOf(section({ id: 'demo.bedienung.limits.de' }))).toHaveLength(1);
  });

  it('meldet Fakten, deren Quelldatei nicht freigegeben ist', () => {
    const m = manifest();
    m.tools[0]!.allowed_files = [];
    expect(
      errorsOf(section(), m)
        .map((f) => f.message)
        .join(),
    ).toMatch(/allowed_files/);
  });
});

describe('Freigabe', () => {
  it('verfällt, wenn der Text nach der Freigabe geändert wird', () => {
    const s = section({ status: 'freigegeben' });
    s.approved = { hash: contentHash(s), date: '2026-11-28', by: 'kodini' };
    expect(isApproved(s)).toBe(true);
    s.content += ' Neu.';
    expect(isApproved(s)).toBe(false);
    expect(checkKnowledgeBase(manifest(), [s]).some((f) => f.severity === 'warnung')).toBe(true);
  });

  it('gilt nicht für Entwürfe, auch mit passendem Hash', () => {
    const s = section();
    s.approved = { hash: contentHash(s), date: '2026-11-28', by: 'kodini' };
    expect(isApproved(s)).toBe(false);
  });
});
