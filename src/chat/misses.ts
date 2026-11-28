/**
 * Protokoll der Fragen ohne Treffer (Kodini 2026-11-28): Damit lässt sich die Wissensbasis gezielt
 * ergänzen. Gespeichert werden nur Zeitpunkt, Sprache, Tool-Seite und der Fragetext, ohne IP-Adresse
 * und ohne Verlauf. E-Mail-Adressen und lange Ziffernfolgen werden vor dem Speichern unkenntlich
 * gemacht. Einträge werden nach `days` Tagen gelöscht; `days = 0` schaltet das Protokoll ab.
 */
import { mkdir, readFile, rename, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { z } from 'zod';
import { LIMITS } from './config.js';

const EntrySchema = z.object({
  at: z.string(),
  lang: z.enum(['de', 'en']),
  page: z.string().nullable(),
  q: z.string(),
});
export type MissEntry = z.infer<typeof EntrySchema>;

const FileSchema = z.object({ entries: z.array(EntrySchema).default([]) });

/** Obergrenze, damit die Datei auch bei Missbrauch klein bleibt (älteste Einträge fallen weg). */
export const MAX_MISSES = 2000;

const DAY_MS = 24 * 60 * 60 * 1000;

/** Macht E-Mail-Adressen und Ziffernfolgen ab 6 Stellen (Telefon, IBAN, Bestellnummer) unkenntlich. */
export function maskPersonal(text: string): string {
  return text
    .replace(/[\p{L}\p{N}._%+-]+@[\p{L}\p{N}.-]+\.[\p{L}]{2,}/gu, '[E-Mail]')
    .replace(/(?:\+?\d[\d\s/.-]{4,}\d)/g, (m) =>
      m.replace(/\D/g, '').length >= 6 ? '[Nummer]' : m,
    );
}

export class MissLog {
  private entries: MissEntry[];
  private saving: Promise<void> = Promise.resolve();
  private dirty = false;

  private constructor(
    private readonly file: string | null,
    entries: MissEntry[],
    readonly days: number,
    private readonly now: () => Date,
  ) {
    this.entries = entries;
  }

  /** Lädt das Protokoll; eine fehlende Datei ergibt ein leeres. `file = null` hält alles im Speicher. */
  static async open(
    file: string | null,
    days: number,
    now: () => Date = () => new Date(),
  ): Promise<MissLog> {
    let raw: unknown = {};
    if (file && days > 0) {
      try {
        raw = JSON.parse(await readFile(file, 'utf8'));
      } catch (e) {
        if ((e as NodeJS.ErrnoException).code !== 'ENOENT') throw e;
      }
    }
    const log = new MissLog(file, FileSchema.parse(raw).entries, days, now);
    // Abgeschaltet: vorhandene Datei leeren, damit keine alten Fragen liegen bleiben.
    if (days <= 0 && file) {
      log.entries = [];
      log.persist();
    } else log.prune();
    return log;
  }

  get enabled(): boolean {
    return this.days > 0;
  }

  add(e: { q: string; lang: 'de' | 'en'; page: string | null | undefined }): void {
    if (!this.enabled) return;
    const q = maskPersonal(e.q.trim().slice(0, LIMITS.questionChars));
    if (!q) return;
    this.entries.push({ at: this.now().toISOString(), lang: e.lang, page: e.page ?? null, q });
    if (this.entries.length > MAX_MISSES) this.entries.splice(0, this.entries.length - MAX_MISSES);
    this.prune(true);
  }

  /** Einträge der letzten `days` Tage, neueste zuerst. */
  list(): MissEntry[] {
    this.prune();
    return [...this.entries].reverse();
  }

  clear(): void {
    this.entries = [];
    this.persist();
  }

  /** Entfernt abgelaufene Einträge; speichert, wenn sich etwas geändert hat (oder `force`). */
  prune(force = false): void {
    const limit = this.now().getTime() - this.days * DAY_MS;
    const before = this.entries.length;
    this.entries = this.entries.filter((e) => Date.parse(e.at) >= limit);
    if (force || this.entries.length !== before) this.persist();
  }

  /** Schreibt atomar (temporäre Datei + rename), Aufrufe werden zusammengefasst. */
  private persist(): void {
    if (!this.file || this.dirty) return;
    this.dirty = true;
    const file = this.file;
    // Nach einem fehlgeschlagenen Schreiben trotzdem weiter speichern.
    this.saving = this.saving
      .catch(() => undefined)
      .then(async () => {
        this.dirty = false;
        await mkdir(path.dirname(file), { recursive: true });
        const tmp = `${file}.${process.pid}.tmp`;
        await writeFile(tmp, JSON.stringify({ entries: this.entries }, null, 2));
        await rename(tmp, file);
      });
    this.saving.catch((err: unknown) => {
      console.error('Protokoll konnte nicht gespeichert werden:', (err as Error).message);
    });
  }

  async flush(): Promise<void> {
    await this.saving.catch(() => undefined);
  }
}
