/**
 * Geschützte Admin-Seite: Modellwahl, Monatsbudget und Zähler. Anmeldung per HTTP Basic Auth
 * (Nutzer „kodini“, Passwort als scrypt-Hash in ADMIN_PASSWORD_HASH). Nur über HTTPS betreiben.
 */
import { randomBytes, scryptSync, timingSafeEqual } from 'node:crypto';
import { MODEL_IDS, MODELS } from './config.js';
import type { MissEntry } from './misses.js';
import type { KbStats } from '../search/index.js';
import type { MonthStats } from './state.js';

export const ADMIN_USER = 'kodini';

export function hashPassword(password: string, salt: Buffer = randomBytes(16)): string {
  const hash = scryptSync(password, salt, 32);
  return `scrypt$${salt.toString('base64')}$${hash.toString('base64')}`;
}

export function verifyPassword(password: string, stored: string): boolean {
  const [scheme, saltB64, hashB64] = stored.split('$');
  if (scheme !== 'scrypt' || !saltB64 || !hashB64) return false;
  const expected = Buffer.from(hashB64, 'base64');
  if (expected.length === 0) return false;
  const actual = scryptSync(password, Buffer.from(saltB64, 'base64'), expected.length);
  return timingSafeEqual(actual, expected);
}

/** Prüft einen Authorization-Header (Basic). */
export function checkBasicAuth(header: string | undefined, stored: string): boolean {
  if (!header?.startsWith('Basic ')) return false;
  const decoded = Buffer.from(header.slice(6), 'base64').toString('utf8');
  const i = decoded.indexOf(':');
  if (i < 0) return false;
  const userOk = decoded.slice(0, i) === ADMIN_USER;
  // Passwort immer prüfen, damit die Antwortzeit nicht verrät, ob der Nutzername stimmt.
  const passOk = verifyPassword(decoded.slice(i + 1), stored);
  return userOk && passOk;
}

const esc = (s: string): string => s.replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);

export interface AdminView {
  model: string;
  budgetUsd: number;
  month: string;
  stats: MonthStats;
  kbVersion: string;
  /** null = Umfang unbekannt (nur Version anzeigen). */
  kbStats: KbStats | null;
  modelAvailable: boolean;
  basePath: string;
  /** null = Protokoll abgeschaltet. */
  misses: { days: number; entries: MissEntry[] } | null;
}

const usd = (n: number): string => `${n.toFixed(2)} $`;

function table(title: string, rec: Record<string, number>): string {
  const rows = Object.entries(rec)
    .sort((a, b) => b[1] - a[1])
    .map(([k, v]) => `<tr><td>${esc(k)}</td><td>${v}</td></tr>`)
    .join('');
  return `<h2>${esc(title)}</h2>${rows ? `<table>${rows}</table>` : '<p>–</p>'}`;
}

/** Zeitpunkt in Schweizer Zeit, z. B. „28.11.2026, 20:15“. */
const when = (iso: string): string =>
  new Date(iso).toLocaleString('de-CH', {
    timeZone: 'Europe/Zurich',
    dateStyle: 'short',
    timeStyle: 'short',
  });

function missSection(m: AdminView['misses']): string {
  if (!m)
    return '<h2>Fragen ohne Treffer</h2><p class="note">Protokoll abgeschaltet (MISS_LOG_DAYS=0).</p>';
  const rows = m.entries
    .map(
      (e) =>
        `<li><span class="note">${esc(when(e.at))} · ${esc(e.lang)} · ${esc(e.page ?? 'ohne Tool-Seite')}</span><br>${esc(e.q)}</li>`,
    )
    .join('');
  return `<h2>Fragen ohne Treffer (${m.entries.length}, letzte ${m.days} Tage)</h2>
<p class="note">Nur Fragetext, Sprache und Tool-Seite, ohne IP-Adresse und Verlauf. E-Mail-Adressen und lange Nummern sind unkenntlich gemacht. Einträge werden nach ${m.days} Tagen automatisch gelöscht.</p>
${rows ? `<ul class="misses">${rows}</ul><button type="button" id="clear">Protokoll leeren</button> <span id="clearmsg" class="note" role="status"></span>` : '<p>–</p>'}`;
}

const LANG_LABELS: Record<string, string> = { de: 'Deutsch', en: 'Englisch' };

function kbSection(version: string, k: KbStats | null): string {
  const rows = [`<tr><td>Version</td><td>${esc(version)}</td></tr>`];
  if (k) {
    const langs = Object.entries(k.byLang)
      .map(([l, n]) => `${esc(LANG_LABELS[l] ?? l)} ${n}`)
      .join(' · ');
    rows.unshift(
      `<tr><td>Abschnitte</td><td id="kb-sections">${k.sections}</td></tr>`,
      `<tr><td>davon je Sprache</td><td>${langs || '–'}</td></tr>`,
      `<tr><td>Tools</td><td>${k.tools}</td></tr>`,
    );
    if (k.exportedAt && !Number.isNaN(Date.parse(k.exportedAt)))
      rows.push(`<tr><td>Exportiert am</td><td>${esc(when(k.exportedAt))}</td></tr>`);
  }
  return `<h2>Wissensbasis</h2><table>${rows.join('')}</table>
<p class="note">Die Zahlen stammen aus der geladenen Datei und stimmen nach jedem Export mit Neustart des Dienstes.</p>`;
}

export function renderAdmin(v: AdminView, nonce: string): string {
  const options = MODEL_IDS.map((id) => {
    const m = MODELS[id];
    const sel = id === v.model ? ' selected' : '';
    return `<option value="${id}"${sel}>${esc(m.label)} (${m.input} $ / ${m.output} $ je Mio. Tokens)</option>`;
  }).join('');
  const s = v.stats;
  const warn = v.modelAvailable
    ? ''
    : '<p class="warn">Kein API-Schlüssel gesetzt: Antworten werden ohne Modell aus den Abschnitten zusammengestellt.</p>';
  return `<!doctype html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex"><title>Chat-Assistent – Verwaltung</title>
<style nonce="${nonce}">
:root{--bg:#fff;--fg:#14213d;--line:#e5e7eb;--muted:#555;--btn:#14213d;--btnfg:#fff}
@media (prefers-color-scheme: dark){:root{--bg:#0b1220;--fg:#e5e7eb;--line:#334155;--muted:#94a3b8;--btn:#fca311;--btnfg:#14213d}}
body{font:15px/1.5 system-ui,sans-serif;max-width:720px;margin:2rem auto;padding:0 1rem;color:var(--fg);background:var(--bg)}
h1{font-size:1.4rem}h2{font-size:1.05rem;margin-top:1.6rem}
table{border-collapse:collapse;width:100%}td{border-bottom:1px solid var(--line);padding:.3rem .4rem}td:last-child{text-align:right}
label{display:block;margin:.6rem 0 .2rem}select,input{font:inherit;padding:.35rem;width:100%;max-width:420px}
button{margin-top:1rem;font:inherit;padding:.45rem 1rem;background:var(--btn);color:var(--btnfg);border:0;border-radius:6px;cursor:pointer}
.note{color:var(--muted)}.warn{color:#c2410c}
.misses{list-style:none;padding:0;margin:0}.misses li{padding:.45rem 0;border-bottom:1px solid var(--line);overflow-wrap:anywhere}
</style></head><body>
<h1>Chat-Assistent – Verwaltung</h1>
${warn}
<form id="f">
<label for="model">Modell</label><select id="model" name="model">${options}</select>
<label for="budget">Monatsbudget in US-Dollar</label><input id="budget" name="budget" type="number" min="1" max="1000" step="1" value="${v.budgetUsd}">
<button type="submit">Speichern</button> <span id="msg" class="note" role="status"></span>
</form>
<h2>Monat ${esc(v.month)}</h2>
<table>
<tr><td>Fragen</td><td>${s.questions}</td></tr>
<tr><td>Kosten</td><td>${usd(s.cost_usd)} von ${usd(v.budgetUsd)}</td></tr>
<tr><td>Tokens Eingabe / Ausgabe</td><td>${s.tokens.input} / ${s.tokens.output}</td></tr>
<tr><td>Tokens Cache gelesen / geschrieben</td><td>${s.tokens.cache_read} / ${s.tokens.cache_write}</td></tr>
</table>
${table('Ergebnisse', s.results)}${table('Fehlerarten', s.errors)}${table('Tools', s.tools)}
${kbSection(v.kbVersion, v.kbStats)}
${missSection(v.misses)}
<p class="note">Antworten werden nicht gespeichert. Fragen werden nur gespeichert, wenn die Wissensbasis nichts dazu enthält (Liste oben).</p>
<script nonce="${nonce}">
document.getElementById('f').addEventListener('submit', async (e) => {
  e.preventDefault();
  const msg = document.getElementById('msg');
  msg.textContent = 'Speichere …';
  const res = await fetch('${v.basePath}/admin/settings', {
    method: 'POST', credentials: 'same-origin',
    headers: { 'content-type': 'application/json', 'x-requested-with': 'fetch' },
    body: JSON.stringify({ model: document.getElementById('model').value, budget_usd: Number(document.getElementById('budget').value) }),
  });
  msg.textContent = res.ok ? 'Gespeichert.' : 'Fehler beim Speichern (' + res.status + ').';
});
const clear = document.getElementById('clear');
if (clear) clear.addEventListener('click', async () => {
  const msg = document.getElementById('clearmsg');
  const res = await fetch('${v.basePath}/admin/misses/clear', {
    method: 'POST', credentials: 'same-origin', headers: { 'x-requested-with': 'fetch' },
  });
  if (res.ok) location.reload(); else msg.textContent = 'Fehler (' + res.status + ').';
});
</script>
</body></html>`;
}
