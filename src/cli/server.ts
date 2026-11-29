/**
 * Startet den Chat-Server.
 *
 *   KB_FILE=out/kb.sqlite ANTHROPIC_API_KEY=… tsx src/cli/server.ts
 *
 * Ohne ANTHROPIC_API_KEY läuft der Server im Vorschaumodus: Antworten werden ohne Modell aus den
 * gefundenen Abschnitten zusammengestellt (keine Kosten).
 */
import { existsSync } from 'node:fs';
import path from 'node:path';
import { loadConfig } from '../chat/config.js';
import { createChatServer } from '../chat/http.js';
import { MissLog } from '../chat/misses.js';
import { AnthropicAdapter, ExtractiveAdapter } from '../chat/model.js';
import { ChatService } from '../chat/service.js';
import { StateStore } from '../chat/state.js';
import { KbIndex } from '../search/index.js';

async function main(): Promise<void> {
  const config = loadConfig();
  const kbFile = path.resolve(config.kbFile);
  if (!existsSync(kbFile)) {
    console.error(`Wissensbasis fehlt: ${kbFile}. Zuerst "npm run kb:export" ausführen.`);
    process.exit(1);
  }
  const index = KbIndex.open(kbFile);
  const forbidden = JSON.parse(index.metaValue('forbidden_terms') ?? '[]') as string[];
  const state = await StateStore.open(path.resolve(config.stateFile), config.defaultBudgetUsd);
  const misses = await MissLog.open(path.resolve(config.missLogFile), config.missLogDays);
  // Abgelaufene Einträge auch ohne neue Fragen stündlich entfernen.
  setInterval(() => misses.prune(), 60 * 60_000).unref();
  const adapter = config.apiKey ? new AnthropicAdapter(config.apiKey) : new ExtractiveAdapter();
  if (!config.apiKey) console.warn('Kein ANTHROPIC_API_KEY: Vorschaumodus ohne Modell.');
  if (index.metaValue('includes_drafts') === 'true')
    console.warn('Achtung: Die Wissensbasis enthält Entwürfe (nur für Tests und Vorschau).');

  const service = new ChatService({
    index,
    state,
    adapter,
    forbiddenTerms: forbidden,
    misses,
  });
  const server = createChatServer({
    config,
    service,
    state,
    misses,
    kbVersion: index.metaValue('version') ?? 'unbekannt',
    // Einmal beim Start gezählt: Die Datei wird nur beim Start geöffnet, ein Deploy lädt neu.
    kbStats: index.stats(),
    modelAvailable: Boolean(config.apiKey),
  });
  server.listen(config.port, config.host, () => {
    console.log(`Chat-Server läuft auf http://${config.host}:${config.port}${config.basePath}/`);
  });

  const shutdown = (): void => {
    server.close(() => {
      void Promise.all([state.flush(), misses.flush()]).then(() => {
        index.close();
        process.exit(0);
      });
    });
    setTimeout(() => process.exit(0), 25_000).unref();
  };
  process.on('SIGTERM', shutdown);
  process.on('SIGINT', shutdown);
}

main().catch((e: unknown) => {
  console.error((e as Error).message);
  process.exit(1);
});
