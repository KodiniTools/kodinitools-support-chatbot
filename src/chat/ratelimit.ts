/**
 * Anfragegrenzen je Besucher. Die IP-Adresse wird nur als gesalzener Hash im Speicher gehalten;
 * das Salz wechselt täglich, so lassen sich Hashes nicht über Tage verknüpfen.
 */
import { createHash, randomBytes } from 'node:crypto';

export class RateLimiter {
  private salt = randomBytes(16);
  private saltDay = '';
  private readonly minute = new Map<string, number[]>();
  private readonly day = new Map<string, number>();

  constructor(
    private readonly perMinute: number,
    private readonly perDay: number,
    private readonly now: () => number = () => Date.now(),
  ) {}

  /** Pseudonymer Schlüssel für eine Adresse (Tageshash). */
  key(ip: string): string {
    this.rotate();
    return createHash('sha256').update(this.salt).update(ip).digest('base64url').slice(0, 22);
  }

  /** Prüft und zählt eine Anfrage. */
  take(key: string): { ok: true } | { ok: false; retryAfterS: number } {
    this.rotate();
    const t = this.now();
    const recent = (this.minute.get(key) ?? []).filter((x) => t - x < 60_000);
    const today = this.day.get(key) ?? 0;
    if (today >= this.perDay) return { ok: false, retryAfterS: this.secondsToMidnight(t) };
    if (recent.length >= this.perMinute) {
      const oldest = recent[0] ?? t;
      return { ok: false, retryAfterS: Math.max(1, Math.ceil((oldest + 60_000 - t) / 1000)) };
    }
    recent.push(t);
    this.minute.set(key, recent);
    this.day.set(key, today + 1);
    if (this.minute.size > 10_000) this.prune(t);
    return { ok: true };
  }

  private prune(t: number): void {
    for (const [k, v] of this.minute) if (!v.some((x) => t - x < 60_000)) this.minute.delete(k);
  }

  private rotate(): void {
    const d = new Date(this.now()).toISOString().slice(0, 10);
    if (d === this.saltDay) return;
    this.saltDay = d;
    this.salt = randomBytes(16);
    this.minute.clear();
    this.day.clear();
  }

  private secondsToMidnight(t: number): number {
    const d = new Date(t);
    const next = Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate() + 1);
    return Math.ceil((next - t) / 1000);
  }
}
