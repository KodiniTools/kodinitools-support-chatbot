/**
 * Liest Übersetzungsdateien (JSON, TS, JS) statisch als flache Schlüssel→Text-Tabelle.
 *
 * TS/JS-Dateien werden nur geparst (TypeScript-AST), nie ausgeführt. Berücksichtigt werden
 * Objektliterale mit Text-Literalen; Ausdrücke, Funktionen und Variablen werden übersprungen.
 */
import ts from 'typescript';

export type FlatStrings = Map<string, string>;

export function flattenJson(raw: string): FlatStrings {
  const out: FlatStrings = new Map();
  walkValue(JSON.parse(raw) as unknown, '', out);
  return out;
}

function walkValue(v: unknown, prefix: string, out: FlatStrings): void {
  if (typeof v === 'string') {
    if (prefix) out.set(prefix, v);
  } else if (Array.isArray(v)) {
    v.forEach((x, i) => walkValue(x, join(prefix, String(i)), out));
  } else if (v && typeof v === 'object') {
    for (const [k, x] of Object.entries(v)) walkValue(x, join(prefix, k), out);
  }
}

const join = (a: string, b: string): string => (a ? `${a}.${b}` : b);

/**
 * Flacht alle Objektliterale einer TS/JS-Datei ab. Verschachtelte Objekte ergeben Pfade
 * (`faq.items.0.question`). Oberste Objekte einer Datei werden ohne Präfix eingetragen,
 * oberste Arrays als `arr<n>` (in Reihenfolge des Vorkommens), Objekte in Variablen unter
 * dem Variablennamen (`const de = {...}` → `de.…`).
 * Bei `{ de: {...}, en: {...} }` liefert `pickRoot('de')` den Teilbaum.
 */
export function flattenScript(source: string, fileName = 'x.ts'): FlatStrings {
  const sf = ts.createSourceFile(fileName, source, ts.ScriptTarget.Latest, true);
  const out: FlatStrings = new Map();
  let arrays = 0;
  const visitTop = (node: ts.Node): void => {
    // `const de = {...}` → Schlüssel unter `de.`, damit mehrere Sprachobjekte einer Datei getrennt bleiben
    if (ts.isVariableDeclaration(node) && ts.isIdentifier(node.name) && node.initializer) {
      let init: ts.Expression = node.initializer;
      while (
        ts.isAsExpression(init) ||
        ts.isSatisfiesExpression(init) ||
        ts.isParenthesizedExpression(init)
      )
        init = init.expression;
      if (ts.isObjectLiteralExpression(init)) {
        walkObject(init, node.name.text, out);
        return;
      }
    }
    if (ts.isObjectLiteralExpression(node)) {
      walkObject(node, '', out);
      return; // verschachtelte Objekte werden in walkObject behandelt
    }
    if (ts.isArrayLiteralExpression(node) && node.elements.some(ts.isObjectLiteralExpression)) {
      walkExpr(node, `arr${arrays++}`, out);
      return;
    }
    ts.forEachChild(node, visitTop);
  };
  visitTop(sf);
  return out;
}

function propName(p: ts.PropertyName): string | undefined {
  if (ts.isIdentifier(p) || ts.isStringLiteral(p) || ts.isNumericLiteral(p)) return p.text;
  if (ts.isNoSubstitutionTemplateLiteral(p)) return p.text;
  return undefined;
}

function textOf(e: ts.Expression): string | undefined {
  if (ts.isStringLiteral(e) || ts.isNoSubstitutionTemplateLiteral(e)) return e.text;
  if (ts.isParenthesizedExpression(e)) return textOf(e.expression);
  if (ts.isAsExpression(e) || ts.isSatisfiesExpression(e)) return textOf(e.expression);
  if (ts.isBinaryExpression(e) && e.operatorToken.kind === ts.SyntaxKind.PlusToken) {
    const l = textOf(e.left);
    const r = textOf(e.right);
    return l !== undefined && r !== undefined ? l + r : undefined;
  }
  return undefined;
}

function walkExpr(e: ts.Expression, prefix: string, out: FlatStrings): void {
  const t = textOf(e);
  if (t !== undefined) {
    if (prefix) out.set(prefix, t);
    return;
  }
  if (ts.isObjectLiteralExpression(e)) walkObject(e, prefix, out);
  else if (ts.isArrayLiteralExpression(e))
    e.elements.forEach((x, i) => walkExpr(x, join(prefix, String(i)), out));
  else if (ts.isAsExpression(e) || ts.isSatisfiesExpression(e) || ts.isParenthesizedExpression(e))
    walkExpr(e.expression, prefix, out);
}

function walkObject(o: ts.ObjectLiteralExpression, prefix: string, out: FlatStrings): void {
  for (const p of o.properties) {
    if (!ts.isPropertyAssignment(p)) continue;
    const name = propName(p.name);
    if (name === undefined) continue;
    walkExpr(p.initializer, join(prefix, name), out);
  }
}

/**
 * Teilbaum unter dem ersten Pfadsegment `root` (z. B. Sprache `de` oder `arr0`), ohne alles
 * davor. `s3.de.faq.q1` ergibt mit `root = 'de'` den Schlüssel `faq.q1`.
 */
export function pickRoot(all: FlatStrings, root: string): FlatStrings {
  const out: FlatStrings = new Map();
  for (const [k, v] of all) {
    const segs = k.split('.');
    const i = segs.indexOf(root);
    if (i >= 0 && i < segs.length - 1) out.set(segs.slice(i + 1).join('.'), v);
  }
  return out;
}

export interface QaPair {
  /** Schlüssel der Frage – dient als stabile Kennung. */
  key: string;
  question: string;
  answer: string;
}

/** Ersetzungen im letzten Schlüsselsegment: Frage-Schlüssel → Antwort-Schlüssel. */
const Q_TO_A: [RegExp, string][] = [
  [/question/g, 'answer'],
  [/Question/g, 'Answer'],
  [/frage/g, 'antwort'],
  [/(^|[^a-zA-Z])q(?=\d|[^a-zA-Z]|$)/g, '$1a'],
  [/(^|[^a-zA-Z])Q(?=\d|[^a-zA-Z]|$)/g, '$1A'],
  [/([a-z])Q(?=\d|[A-Z_]|$)/g, '$1A'],
];

/** Frage und Antwort unter derselben Nummer: `faq_q1_title` → `faq_q1_text`. */
const TITLE_TO_TEXT: [RegExp, string][] = [
  [/([_-])title$/, '$1text'],
  [/([_-])title$/, '$1answer'],
  [/Title$/, 'Text'],
  [/^title$/, 'text'],
];

/**
 * Antworten, die mit „:“ enden, leiten eine Liste ein. Die Listenpunkte stehen in Nachbar-
 * schlüsseln (`landingFaq6Answer` → `landingFaq6Item1…`, `faq.a1` → `faq.a1.items.0…`).
 */
function withListItems(strings: FlatStrings, aKey: string, answer: string): string {
  if (!answer.trimEnd().endsWith(':')) return answer;
  const stem = aKey.replace(/(?:[._-]?(?:answer|Answer|antwort|text|Text|a|A))$/, '');
  const items: string[] = [];
  const esc = stem.replace(/[.*+?^$()|[\]\\{}]/g, '\\$&');
  const re = new RegExp(
    `^${esc}(?:[._-]?(?:items?|Items?|list|List|points?|Points?|steps?|Steps?))?[._-]?\\d+$`,
  );
  for (const [k, v] of strings) {
    if (k === aKey || !re.test(k)) continue;
    if (k.startsWith(stem) && !/(?:question|Question|frage|[^a-zA-Z]q|Q)\d*$/.test(k))
      items.push(v.trim());
  }
  if (!items.length) {
    for (const [k, v] of strings) if (k.startsWith(`${aKey}.`)) items.push(v.trim());
  }
  return items.length ? `${answer.trim()}\n${items.map((i) => `- ${i}`).join('\n')}` : answer;
}

/**
 * Findet Frage/Antwort-Paare in einer flachen Tabelle. Es zählen nur Schlüssel, deren Pfad
 * `filter` erfüllt (Standard: enthält „faq“). Paare entstehen, wenn zu einem Frage-Schlüssel
 * genau der passende Antwort-Schlüssel existiert.
 */
export function findQaPairs(
  strings: FlatStrings,
  filter: (key: string) => boolean = (k) => /faq/i.test(k),
): QaPair[] {
  const out: QaPair[] = [];
  const seen = new Set<string>();
  const add = (key: string, question: string, aKey: string): boolean => {
    const answer = strings.get(aKey);
    if (answer === undefined || seen.has(key)) return false;
    seen.add(key);
    out.push({
      key,
      question: question.trim(),
      answer: withListItems(strings, aKey, answer).trim(),
    });
    return true;
  };
  for (const [key, question] of strings) {
    if (!filter(key)) continue;
    const segs = key.split('.');
    // Variante 1: letztes Segment trägt die Rolle (faq_q1 → faq_a1, question → answer)
    // Variante 2: vorletztes Segment trägt die Rolle (faq.q1.text → faq.a1.text)
    for (let pos = segs.length - 1; pos >= Math.max(0, segs.length - 2); pos--) {
      const seg = segs[pos] ?? '';
      for (const [re, rep] of Q_TO_A) {
        const aSeg = seg.replace(re, rep);
        if (aSeg === seg) continue;
        add(key, question, [...segs.slice(0, pos), aSeg, ...segs.slice(pos + 1)].join('.'));
      }
    }
    if (!seen.has(key) && /(^|[^a-z])q\d/i.test(key)) {
      const last = segs[segs.length - 1] ?? '';
      for (const [re, rep] of TITLE_TO_TEXT) {
        const aSeg = last.replace(re, rep);
        if (aSeg !== last) add(key, question, [...segs.slice(0, -1), aSeg].join('.'));
      }
    }
  }
  return out;
}
