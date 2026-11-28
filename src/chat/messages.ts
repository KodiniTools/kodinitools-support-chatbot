/** Feste Besuchertexte des Chats (Sie-Form, DE/EN). Links werden als Markdown ausgegeben. */
import type { Lang } from '../kb/schema.js';

interface Links {
  overview: string;
  contact: string;
}

const T = {
  de: {
    clarify: (names: string[]) =>
      `Zu welchem Tool ist Ihre Frage? In Frage kommen: ${names.join(', ')}. Bitte nennen Sie das Tool in Ihrer Frage.`,
    none: (l: Links) =>
      `Dazu habe ich in meinen Unterlagen leider nichts gefunden. Eine Übersicht aller Tools finden Sie auf der [Startseite](${l.overview}). Für weitere Fragen nutzen Sie bitte das [Kontaktformular](${l.contact}).`,
    unavailable: (l: Links) =>
      `Der Assistent ist im Moment nicht verfügbar. Eine Übersicht aller Tools finden Sie auf der [Startseite](${l.overview}). Für Fragen nutzen Sie bitte das [Kontaktformular](${l.contact}).`,
    rateLimited:
      'Sie haben in kurzer Zeit viele Fragen gestellt. Bitte versuchen Sie es gleich noch einmal.',
    failed: (l: Links) =>
      `Die Antwort konnte gerade nicht erstellt werden. Bitte versuchen Sie es noch einmal oder nutzen Sie das [Kontaktformular](${l.contact}).`,
    blocked: (l: Links) =>
      `Diese Frage kann ich hier leider nicht beantworten. Bitte nutzen Sie das [Kontaktformular](${l.contact}).`,
    invalid: 'Bitte stellen Sie eine Frage mit höchstens 500 Zeichen.',
  },
  en: {
    clarify: (names: string[]) =>
      `Which tool is your question about? Possible tools: ${names.join(', ')}. Please name the tool in your question.`,
    none: (l: Links) =>
      `Unfortunately I could not find anything about this in my documentation. You will find an overview of all tools on the [home page](${l.overview}). For further questions, please use the [contact form](${l.contact}).`,
    unavailable: (l: Links) =>
      `The assistant is not available at the moment. You will find an overview of all tools on the [home page](${l.overview}). For questions, please use the [contact form](${l.contact}).`,
    rateLimited: 'You have asked many questions in a short time. Please try again in a moment.',
    failed: (l: Links) =>
      `The answer could not be created right now. Please try again or use the [contact form](${l.contact}).`,
    blocked: (l: Links) =>
      `Unfortunately I cannot answer this question here. Please use the [contact form](${l.contact}).`,
    invalid: 'Please ask a question with at most 500 characters.',
  },
} as const;

export function texts(lang: Lang): (typeof T)[Lang] {
  return T[lang];
}
export type { Links };
