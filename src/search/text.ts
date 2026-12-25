/**
 * Textaufbereitung für die Suche. Index und Anfrage werden gleich gefaltet, damit
 * „Größe“, „Groesse“, „Grösse“ und „Grosse“ denselben Suchbegriff ergeben.
 */
import type { Lang } from '../kb/schema.js';

/** Faltet Umlaute und ß in beiden Schreibweisen auf eine Form (ä/ae → a, ß → ss). */
export function fold(s: string): string {
  return s
    .toLowerCase()
    .replace(/ä/g, 'a')
    .replace(/ö/g, 'o')
    .replace(/ü/g, 'u')
    .replace(/ß/g, 'ss')
    .replace(/ae/g, 'a')
    .replace(/oe/g, 'o')
    .replace(/ue/g, 'u');
}

const STOP: Record<Lang, ReadonlySet<string>> = {
  de: new Set(
    (
      'der die das den dem des ein eine einer eines einem einen und oder aber auch als am an auf aus bei bis da damit dann ' +
      'dass denn doch du er es etwas für gibt habe haben hat hier ich ihr ihre ihren im in ist ja kann kannst können man ' +
      'mein meine meinen meiner mich mir mit muss nach nicht noch nur ob schon sehr sein sich sie sind so über um und uns ' +
      'unter vom von vor war was welche welcher welches wenn wer werden wie wieso wird wo wofür womit zu zum zur warum ' +
      'bitte hallo danke dort dies diese dieser dieses jetzt mal sollte soll möchte will würde geht gehen gut viel viele ' +
      'darf dürfen müssen kein keine meinem ihrem ihr eigentlich gerne genau einfach ' +
      'bekomme bekommen bedeutet bedeuten heißt funktioniert klappt mache machen tun tue ' +
      'zwei drei vier fünf sechs sieben acht neun zehn elf zwölf zwanzig dreißig fünfzig hundert tausend dutzend'
    ).split(' '),
  ),
  en: new Set(
    (
      'a an and are as at be by can could do does for from have has how i if in into is it its me my no not of on or our ' +
      'please should so than that the their them then there these this to us was we what when where which who why will ' +
      'with would you your hello hi thanks there way get may must any some just ' +
      'mean means does work works make got ' +
      'two three four five six seven eight nine ten eleven twelve twenty thirty fifty hundred thousand dozen'
    ).split(' '),
  ),
};

/** Wörter der Anfrage (Kleinbuchstaben, ohne Satzzeichen). */
export function words(query: string): string[] {
  return query.toLowerCase().match(/[\p{L}\p{N}]+/gu) ?? [];
}

/** Leichte Stammformbildung für Präfixsuche: „dateien“ → „datei“, „videos“ → „video“. */
export function stem(w: string, lang: Lang): string {
  const suffixes =
    lang === 'de' ? ['ungen', 'en', 'er', 'es', 'e', 'n', 's'] : ['ing', 'es', 's', 'ed'];
  for (const s of suffixes) {
    if (s === 's' && w.endsWith('ss')) continue;
    if (w.endsWith(s) && w.length - s.length >= 4) return w.slice(0, -s.length);
  }
  return w;
}

/**
 * Gleichbedeutende Begriffe (gefaltet und gestemmt), die die Texte anders benennen.
 * Bewusst klein gehalten; nur Fälle, die in den Testfragen fehlten.
 */
const SYNONYMS: Record<Lang, Record<string, string[]>> = {
  de: {
    handy: ['smartphon', 'mobil', 'tablet'],
    smartphon: ['handy', 'mobil'],
    gratis: ['kostenlos'],
    jpg: ['jpeg'],
    jpeg: ['jpg'],
    heic: ['heif'],
    // „Wie wandle ich … um?“: trennbares Verb, der Stamm trifft „umwandeln“ sonst nicht
    wandl: ['umwandel', 'umwandl', 'wandel', 'konvertier'],
  },
  en: {
    phone: ['smartphon', 'mobil', 'tablet'],
    cellphone: ['smartphon', 'mobil'],
    smartphone: ['mobil'],
    jpg: ['jpeg'],
    jpeg: ['jpg'],
    heic: ['heif'],
  },
};

/**
 * Suchbegriffe der Anfrage: ohne Stoppwörter, gefaltet, gestemmt, ohne Dubletten.
 * Jeder Eintrag ist eine Gruppe gleichwertiger Schreibweisen (Begriff plus Synonyme).
 */
export function queryTerms(query: string, lang: Lang): string[][] {
  const out = new Map<string, string[]>();
  for (const w of words(query)) {
    if (w.length < 2 || STOP[lang].has(w)) continue;
    const f = fold(w);
    const t = f.length >= 4 ? stem(f, lang) : f;
    if (!out.has(t)) out.set(t, [t, ...(SYNONYMS[lang][t] ?? [])]);
  }
  return [...out.values()];
}

/**
 * FTS5-Ausdruck: Begriffe ODER-verknüpft, ab 3 Zeichen als Präfix.
 * Jeder Begriff steht in Anführungszeichen, damit FTS5-Syntax in der Anfrage wirkungslos bleibt.
 */
export function ftsQuery(terms: string[]): string | null {
  const parts = terms
    .map((t) => t.replace(/"/g, ''))
    .filter((t) => t.length > 0)
    .map((t) => (t.length >= 3 ? `"${t}"*` : `"${t}"`));
  return parts.length ? parts.join(' OR ') : null;
}
