/**
 * PM2-Konfiguration des Chat-Servers.
 *
 *   pm2 start deploy/ecosystem.config.cjs && pm2 save
 *
 * Läuft aus dem Repository-Verzeichnis; Einstellungen kommen aus .env (siehe .env.example).
 */
module.exports = {
  apps: [
    {
      name: 'kodini-chat',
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
