// Ensayo de la demo de punta a punta. No forma parte del CI: se corre a mano antes de presentar.
//   cd e2e && set -a && . ../.env && set +a && ITEM=101 npx playwright test -c demo/playwright.config.js
const { defineConfig, devices } = require('@playwright/test');

module.exports = defineConfig({
  testDir: '.',
  testMatch: 'demo.spec.js',
  timeout: 120_000,
  expect: { timeout: 15_000 },
  workers: 1,
  retries: 0,
  reporter: [['list']],
  outputDir: '../../target/e2e-demo',
  use: {
    baseURL: (process.env.BASE || 'https://localhost:8443/Rabbit') + '/',
    ignoreHTTPSErrors: true,
    locale: 'es-AR',
    viewport: { width: 1280, height: 800 },
  },
  projects: [{ name: 'chromium', use: { ...devices['Desktop Chrome'], viewport: { width: 1280, height: 800 } } }],
});
