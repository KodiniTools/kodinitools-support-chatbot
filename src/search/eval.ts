/**
 * Testfragen für die Suche: Jede Frage nennt das erwartete Ergebnis (Antwort für ein Tool,
 * Rückfrage oder kein Treffer) und optional einen Abschnitt, der unter den Treffern sein muss.
 */
import { z } from 'zod';
import { LANGS } from '../kb/schema.js';
import type { KbIndex, SearchResult } from './index.js';

export const SearchQuestionSchema = z
  .object({
    q: z.string().min(2),
    lang: z.enum(LANGS),
    page: z.string().optional(),
    expect: z.enum(['answer', 'clarify', 'none']),
    /** Bei answer: erwartetes Tool (erstes Tool der Antwort). */
    tool: z.string().optional(),
    /** Bei answer: Teil einer Abschnitts-ID, die unter den Treffern sein muss (bei Liste: einer davon). */
    hit: z.union([z.string(), z.array(z.string()).min(1)]).optional(),
    /** Bei clarify: Tools, die als Kandidaten genannt werden müssen. */
    candidates: z.array(z.string()).optional(),
  })
  .strict();
export type SearchQuestion = z.infer<typeof SearchQuestionSchema>;

export const SearchQuestionsSchema = z.object({
  schema_version: z.literal(1),
  questions: z.array(SearchQuestionSchema).min(1),
});

export interface EvalRow {
  question: SearchQuestion;
  result: SearchResult;
  ok: boolean;
  problem?: string;
}

function check(q: SearchQuestion, r: SearchResult): string | null {
  if (r.kind !== q.expect) return `erwartet ${q.expect}, erhalten ${r.kind}`;
  if (r.kind === 'answer') {
    if (q.tool && r.tools[0]?.tool_id !== q.tool)
      return `erwartet Tool ${q.tool}, erhalten ${r.tools.map((t) => t.tool_id).join(', ')}`;
    const wanted = q.hit === undefined ? [] : [q.hit].flat();
    if (wanted.length && !r.hits.some((h) => wanted.some((w) => h.id.includes(w))))
      return `Abschnitt „${wanted.join('“ oder „')}“ fehlt (Treffer: ${r.hits.map((h) => h.id).join(', ')})`;
  }
  if (r.kind === 'clarify' && q.candidates) {
    const got = r.candidates.map((c) => c.tool_id);
    const missing = q.candidates.filter((c) => !got.includes(c));
    if (missing.length)
      return `Kandidaten fehlen: ${missing.join(', ')} (erhalten ${got.join(', ')})`;
  }
  return null;
}

export function runSearchEval(index: KbIndex, questions: SearchQuestion[]): EvalRow[] {
  return questions.map((question) => {
    const result = index.search(question.q, { lang: question.lang, pageTool: question.page });
    const problem = check(question, result);
    return problem ? { question, result, ok: false, problem } : { question, result, ok: true };
  });
}

export function describeResult(r: SearchResult): string {
  switch (r.kind) {
    case 'answer':
      return `Antwort [${r.tools.map((t) => t.tool_id).join(', ')}]: ${r.hits.map((h) => h.id).join(', ')}`;
    case 'clarify':
      return `Rückfrage: ${r.candidates.map((c) => c.tool_id).join(', ')}`;
    case 'none':
      return 'kein Treffer';
    default: {
      const never: never = r;
      return never;
    }
  }
}
