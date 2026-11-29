import js from '@eslint/js';
import tseslint from 'typescript-eslint';

export default tseslint.config(
  { ignores: ['node_modules', 'out', 'kb/.state', 'scripts'] },
  js.configs.recommended,
  ...tseslint.configs.strict,
  { files: ['test/**/*.ts'], rules: { '@typescript-eslint/no-non-null-assertion': 'off' } },
  {
    // Widget: klassisches Browser-Skript ohne Build (ES2020, kein Modul).
    files: ['widget/**/*.js'],
    languageOptions: {
      sourceType: 'script',
      globals: Object.fromEntries(
        [
          'window',
          'document',
          'location',
          'navigator',
          'sessionStorage',
          'customElements',
          'HTMLElement',
          'MutationObserver',
          'ResizeObserver',
          'AbortController',
          'TextDecoder',
          'URLSearchParams',
          'fetch',
          'requestAnimationFrame',
          'setTimeout',
          'clearTimeout',
          'setInterval',
          'clearInterval',
          'cancelAnimationFrame',
          'getComputedStyle',
        ].map((g) => [g, 'readonly']),
      ),
    },
    rules: { '@typescript-eslint/no-this-alias': 'off' },
  },
  {
    // PM2-Konfiguration (CommonJS)
    files: ['deploy/**/*.cjs'],
    languageOptions: {
      sourceType: 'commonjs',
      globals: { module: 'writable', __dirname: 'readonly' },
    },
  },
);
