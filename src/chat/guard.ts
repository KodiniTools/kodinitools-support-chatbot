/**
 * Antwortprüfung während des Streamings.
 *
 * Text wird nur bis zum letzten Leerzeichen weitergegeben, damit Links und Begriffe vollständig
 * geprüft werden, bevor sie den Browser erreichen. Links zu fremden Domains werden entfernt
 * (der Linktext bleibt). Enthält die Antwort einen gesperrten Begriff oder ein internes Detail,
 * wird sie abgebrochen; bereits gesendeter Text war bis dahin geprüft und unauffällig.
 */
import { FORBIDDEN_PATTERNS } from '../kb/rules.js';

const ALLOWED_HOSTS = new Set(['kodinitools.com', 'www.kodinitools.com']);
const MD_LINK = /\[([^\]\n]*)\]\(([^)\s]*)\)/g;
const BARE_URL = /\b(?:https?:\/\/|www\.)[^\s)<>"'\]]+/gi;

export function isAllowedUrl(raw: string): boolean {
  try {
    const u = new URL(raw);
    return u.protocol === 'https:' && ALLOWED_HOSTS.has(u.hostname) && u.port === '' && !u.username;
  } catch {
    return false;
  }
}

/** Entfernt fremde Links. Markdown-Links behalten ihren Text, nackte fremde URLs entfallen. */
export function sanitizeLinks(text: string): string {
  const keep: string[] = [];
  const masked = text.replace(MD_LINK, (_m, label: string, url: string) => {
    if (!isAllowedUrl(url)) return label;
    keep.push(`[${label}](${url})`);
    return `\u0000${keep.length - 1}\u0000`;
  });
  const cleaned = masked.replace(BARE_URL, (url) => {
    const trimmed = url.replace(/[.,;:!?]+$/, '');
    return isAllowedUrl(trimmed) ? url : url.slice(trimmed.length);
  });
  // eslint-disable-next-line no-control-regex
  return cleaned.replace(/\u0000(\d+)\u0000/g, (_m, i: string) => keep[Number(i)] ?? '');
}

export interface GuardFinding {
  why: string;
}

export function findForbidden(text: string, terms: readonly string[]): GuardFinding | null {
  for (const t of terms) if (t && text.includes(t)) return { why: 'gesperrter Begriff' };
  // Erlaubte Links vor der Musterprüfung entfernen (z. B. ?lang=en ist unkritisch).
  const withoutLinks = text.replace(BARE_URL, (u) =>
    isAllowedUrl(u.replace(/[.,;:!?]+$/, '')) ? ' ' : u,
  );
  for (const p of FORBIDDEN_PATTERNS) if (p.re.test(withoutLinks)) return { why: p.why };
  return null;
}

export class AnswerGuard {
  private pending = '';
  private sent = '';
  private stopped: GuardFinding | null = null;

  constructor(private readonly terms: readonly string[]) {}

  get blocked(): GuardFinding | null {
    return this.stopped;
  }

  /** Nimmt einen Textteil des Modells an und gibt den geprüften, sendbaren Teil zurück. */
  push(delta: string): string {
    if (this.stopped) return '';
    this.pending += delta;
    const cut = Math.max(this.pending.lastIndexOf(' '), this.pending.lastIndexOf('\n'));
    if (cut < 0) return '';
    const chunk = this.pending.slice(0, cut + 1);
    this.pending = this.pending.slice(cut + 1);
    return this.emit(chunk);
  }

  /** Gibt den Rest am Ende der Antwort frei. */
  end(): string {
    if (this.stopped) return '';
    const chunk = this.pending;
    this.pending = '';
    return this.emit(chunk);
  }

  /** Gesamter gesendeter Text (für den Verlauf im Browser). */
  get text(): string {
    return this.sent;
  }

  private emit(chunk: string): string {
    const clean = sanitizeLinks(chunk);
    // Geprüft wird der gesamte Text, damit über Teilgrenzen verteilte Begriffe auffallen.
    const finding = findForbidden(this.sent + clean, this.terms);
    if (finding) {
      this.stopped = finding;
      return '';
    }
    this.sent += clean;
    return clean;
  }
}
