/** Spracherkennung der Frage: einfache Markerwörter, sonst Seitensprache, sonst Deutsch. */
import type { Lang } from '../kb/schema.js';

const DE = new Set(
  'ich wie was wo warum kann können ist sind der die das ein eine nicht mit und oder für meine mein datei dateien bitte geht welche wird werden gibt'.split(
    ' ',
  ),
);
const EN = new Set(
  'i how what where why can is are the a an not with and or for my file files please does do which will there'.split(
    ' ',
  ),
);

export function detectLang(question: string, pageLang: Lang | undefined): Lang {
  const ws = question.toLowerCase().match(/[\p{L}]+/gu) ?? [];
  let de = 0;
  let en = 0;
  for (const w of ws) {
    if (DE.has(w)) de++;
    if (EN.has(w)) en++;
  }
  if (/[äöüß]/i.test(question)) de += 2;
  if (de > en) return 'de';
  if (en > de) return 'en';
  return pageLang ?? 'de';
}
