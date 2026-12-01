/**
 * PM2-Konfiguration der Test-Instanz (Entwürfe testen, siehe deploy/TEST-INSTANZ.md).
 *
 *   pm2 start deploy/ecosystem.test.config.cjs
 *
 * Läuft aus einem eigenen Verzeichnis mit eigener .env (anderer Port, BASE_PATH=/chat-api-test).
 */
module.exports = {
  apps: [
    {
      name: 'kodini-chat-test',
      cwd: __dirname + '/..',
      script: 'src/cli/server.ts',
      interpreter: 'node',
      node_args: '--env-file=.env --import tsx --disable-warning=ExperimentalWarning',
      instances: 1,
      exec_mode: 'fork',
      max_memory_restart: '300M',
      kill_timeout: 30000,
      env: { NODE_ENV: 'production' },
    },
  ],
};
