/**
 * Schema der Wissensbasis.
 *
 * - `kb/sources.json`  = Quellmanifest (Tools, erlaubte Quelldateien, öffentliche URLs, Fakten mit Prüfregeln)
 * - `kb/sections/*.json` = Abschnitte je Tool (Besuchertext + interne Nachweise)
 *
 * Interne Felder (`provenance`, `review_note`, Fakten-Quellen) werden nie exportiert.
 */
import { z } from 'zod';

export const LANGS = ['de', 'en'] as const;
export type Lang = (typeof LANGS)[number];

export const PROCESSING = ['browser', 'server', 'hybrid'] as const;
export type Processing = (typeof PROCESSING)[number];

export const TOPICS = ['ueberblick', 'bedienung', 'anleitung', 'faq', 'technik', 'fehler'] as const;
export type Topic = (typeof TOPICS)[number];

export const STATUS = ['entwurf', 'freigegeben', 'zu_pruefen'] as const;
export type Status = (typeof STATUS)[number];

const kodiniUrl = z
  .string()
  .url()
  .refine(
    (u) => new URL(u).hostname === 'kodinitools.com',
    'Nur öffentliche URLs auf kodinitools.com',
  );

const toolId = z.string().regex(/^[a-z0-9-]+$/, 'tool_id: nur a-z, 0-9 und -');

const i18n = <T extends z.ZodTypeAny>(t: T) => z.object({ de: t, en: t });

/** Prüfregel: liest einen Wert per Regex (erste Gruppe) aus einer Repo-Datei. */
export const RepoCheckSchema = z.object({
  repo: z.string().min(1),
  path: z.string().min(1),
  pattern: z.string().min(1),
});

/** Prüfregel: sucht einen Wert per Regex (erste Gruppe) in einer öffentlichen Seite. */
export const LiveCheckSchema = z.object({
  url: kodiniUrl,
  pattern: z.string().min(1),
});

export const FactSchema = z.object({
  id: z.string().regex(/^[a-z0-9-]+\.[a-z0-9_-]+$/, 'Fakt-ID: <tool_id>.<name>'),
  description: z.string().min(1),
  expected: z.string().min(1),
  repo_check: RepoCheckSchema.optional(),
  live_check: LiveCheckSchema.optional(),
});
export type Fact = z.infer<typeof FactSchema>;

export const RepoSchema = z.object({
  name: z.string().min(1),
  github: z.string().regex(/^[\w.-]+\/[\w.-]+$/),
  branch: z.string().min(1).default('main'),
});

export const ToolSchema = z.object({
  tool_id: toolId,
  published: z.boolean(),
  name: i18n(z.string().min(1)),
  repo: z.string().min(1).nullable(),
  processing: z.enum(PROCESSING).nullable(),
  public_url: i18n(kodiniUrl),
  app_url: i18n(kodiniUrl).optional(),
  aliases: z.array(z.string().min(2)).min(1),
  /** Dateien, aus denen Fakten gelesen werden dürfen (relativ zum Repo). */
  allowed_files: z.array(z.string().min(1)).default([]),
  facts: z.array(FactSchema).default([]),
});
export type Tool = z.infer<typeof ToolSchema>;

export const ManifestSchema = z.object({
  schema_version: z.literal(1),
  site: z.object({
    overview_url: i18n(kodiniUrl),
    contact_url: i18n(kodiniUrl),
  }),
  /** Tools, die nie in Wissensbasis oder Antworten erscheinen dürfen. */
  excluded_tools: z.array(z.string()).default([]),
  /** Pfade/Begriffe, die nie in Besuchertexten stehen dürfen (zusätzlich zu den festen Regeln). */
  forbidden_terms: z.array(z.string()).default([]),
  repos: z.array(RepoSchema),
  tools: z.array(ToolSchema).min(1),
});
export type Manifest = z.infer<typeof ManifestSchema>;

export const ProvenanceSchema = z.object({
  repo: z.string().min(1),
  commit: z.string().regex(/^[0-9a-f]{7,40}$/),
  path: z.string().min(1),
  lines: z.string().optional(),
});

export const ApprovalSchema = z.object({
  /** sha256 über title+keywords+content+public_url zum Zeitpunkt der Freigabe */
  hash: z.string().regex(/^[0-9a-f]{64}$/),
  date: z.string().regex(/^\d{4}-\d{2}-\d{2}$/),
  by: z.string().min(1),
});

export const SectionSchema = z.object({
  id: z
    .string()
    .regex(/^[a-z0-9-]+\.[a-z]+\.[a-z0-9-]+\.(de|en)$/, 'ID: <tool>.<topic>.<slug>.<lang>'),
  tool_id: toolId,
  lang: z.enum(LANGS),
  topic: z.enum(TOPICS),
  status: z.enum(STATUS),
  title: z.string().min(3).max(140),
  keywords: z.array(z.string().min(2)).min(2),
  public_url: kodiniUrl,
  content: z.string().min(20).max(2500),
  /** Fakten (aus dem Manifest), auf denen der Text beruht – für Widerspruchsprüfung */
  facts: z.array(z.string()).default([]),
  review_note: z.string().optional(),
  provenance: z.array(ProvenanceSchema).min(1),
  approved: ApprovalSchema.optional(),
});
export type Section = z.infer<typeof SectionSchema>;

export const SectionFileSchema = z.object({
  tool_id: toolId,
  sections: z.array(SectionSchema).min(1),
});
export type SectionFile = z.infer<typeof SectionFileSchema>;
