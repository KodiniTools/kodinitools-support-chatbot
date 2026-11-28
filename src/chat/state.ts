/**
 * Dauerhafter Zustand des Chat-Servers: gewähltes Modell, Monatsbudget und Zähler.
 * Es werden keine Fragen, Antworten oder IP-Adressen gespeichert, nur Zahlen je Monat.
 */
import { mkdir, readFile, rename, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { z } from 'zod';
import { DEFAULT_MODEL, MODEL_IDS, MODELS, type ModelId } from './config.js';

const Counter = z.record(z.string(), z.number().int().nonnegative());

const MonthSchema = z.object({
  questions: z.number().int().nonnegative().default(0),
  results: Counter.default({}),
  errors: Counter.default({}),
  tools: Counter.default({}),
  tokens: z
    .object({
      input: z.number().nonnegative().default(0),
      output: z.number().nonnegative().default(0),
      cache_read: z.number().nonnegative().default(0),
      cache_write: z.number().nonnegative().default(0),
    })
    .default({}),
  cost_usd: z.number().nonnegative().default(0),
});
export type MonthStats = z.infer<typeof MonthSchema>;

const StateSchema = z.object({
  model: z.enum(MODEL_IDS).default(DEFAULT_MODEL),
  budget_usd: z.number().positive().optional(),
  months: z.record(z.string().regex(/^\d{4}-\d{2}$/), MonthSchema).default({}),
});
export type ChatState = z.infer<typeof StateSchema>;

export interface Usage {
  input: number;
  output: number;
  cacheRead: number;
  cacheWrite: number;
}

export function costOf(model: ModelId, u: Usage): number {
  const p = MODELS[model];
  return (
    (u.input * p.input +
      u.output * p.output +
      u.cacheRead * p.cacheRead +
      u.cacheWrite * p.cacheWrite) /
    1_000_000
  );
}

export const monthKey = (d: Date = new Date()): string => d.toISOString().slice(0, 7);

function emptyMonth(): MonthStats {
  return MonthSchema.parse({});
}

export class StateStore {
  private state: ChatState;
  /** Kosten laufender Anfragen, die noch nicht abgerechnet sind. */
  private reserved = 0;
  private saving: Promise<void> = Promise.resolve();
  private dirty = false;

  private constructor(
    private readonly file: string | null,
    state: ChatState,
    private readonly defaultBudget: number,
    private readonly now: () => Date,
  ) {
    this.state = state;
  }

  /** Lädt den Zustand; eine fehlende Datei ergibt den Startzustand. `file = null` hält alles im Speicher. */
  static async open(
    file: string | null,
    defaultBudget: number,
    now: () => Date = () => new Date(),
  ): Promise<StateStore> {
    let raw: unknown = {};
    if (file) {
      try {
        raw = JSON.parse(await readFile(file, 'utf8'));
      } catch (e) {
        if ((e as NodeJS.ErrnoException).code !== 'ENOENT') throw e;
      }
    }
    return new StateStore(file, StateSchema.parse(raw), defaultBudget, now);
  }

  get model(): ModelId {
    return this.state.model;
  }

  get budgetUsd(): number {
    return this.state.budget_usd ?? this.defaultBudget;
  }

  month(key = monthKey(this.now())): MonthStats {
    return this.state.months[key] ?? emptyMonth();
  }

  months(): Record<string, MonthStats> {
    return structuredClone(this.state.months);
  }

  setSettings(s: { model?: ModelId; budget_usd?: number }): void {
    if (s.model) this.state.model = s.model;
    if (s.budget_usd !== undefined) this.state.budget_usd = s.budget_usd;
    this.persist();
  }

  /** Reserviert die geschätzten Kosten; false, wenn das Monatsbudget dafür nicht reicht. */
  reserve(estimateUsd: number): boolean {
    if (this.month().cost_usd + this.reserved + estimateUsd > this.budgetUsd) return false;
    this.reserved += estimateUsd;
    return true;
  }

  /**
   * Gibt die Reservierung frei und bucht die tatsächlichen Kosten. Ist die Nutzung unbekannt
   * (Abbruch, Fehler), wird vorsichtshalber die Schätzung gebucht.
   */
  settle(estimateUsd: number, model: ModelId, usage: Usage | null): number {
    this.reserved = Math.max(0, this.reserved - estimateUsd);
    const cost = usage ? costOf(model, usage) : estimateUsd;
    this.update((m) => {
      if (usage) {
        m.tokens.input += usage.input;
        m.tokens.output += usage.output;
        m.tokens.cache_read += usage.cacheRead;
        m.tokens.cache_write += usage.cacheWrite;
      }
      m.cost_usd += cost;
    });
    return cost;
  }

  /** Zählt eine Frage mit Ergebnisart, Tool und optional Fehlerart. */
  count(result: string, tool: string | null, error?: string): void {
    this.update((m) => {
      m.questions++;
      m.results[result] = (m.results[result] ?? 0) + 1;
      if (tool) m.tools[tool] = (m.tools[tool] ?? 0) + 1;
      if (error) m.errors[error] = (m.errors[error] ?? 0) + 1;
    });
  }

  private update(fn: (m: MonthStats) => void): void {
    const key = monthKey(this.now());
    const m = this.state.months[key] ?? emptyMonth();
    fn(m);
    this.state.months[key] = m;
    this.persist();
  }

  /** Schreibt atomar (temporäre Datei + rename), Aufrufe werden zusammengefasst. */
  private persist(): void {
    if (!this.file) return;
    if (this.dirty) return;
    this.dirty = true;
    const file = this.file;
    this.saving = this.saving.then(async () => {
      this.dirty = false;
      await mkdir(path.dirname(file), { recursive: true });
      const tmp = `${file}.${process.pid}.tmp`;
      await writeFile(tmp, JSON.stringify(this.state, null, 2));
      await rename(tmp, file);
    });
    this.saving.catch((e: unknown) => {
      console.error('Zustand konnte nicht gespeichert werden:', (e as Error).message);
    });
  }

  /** Wartet, bis alle Schreibvorgänge abgeschlossen sind. */
  async flush(): Promise<void> {
    await this.saving.catch(() => undefined);
  }
}
