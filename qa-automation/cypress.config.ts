import { defineConfig } from 'cypress'

// The app under test is already deployed: BASE_URL points at its frontend. This harness never
// boots the app or a database, and never mocks the backend. retries 0 so a flake fails loudly.
// BASE_URL may come from the shell or from qa-automation/.env (shell wins; see .env.example).
try {
  process.loadEnvFile(new URL('.env', import.meta.url))
} catch {}
const baseUrl = process.env.BASE_URL
if (!baseUrl) throw new Error('BASE_URL is not set — e.g. BASE_URL=https://qa.example.com npm test')

export default defineConfig({
  e2e: {
    baseUrl,
    specPattern: 'cypress/e2e/**/*.cy.ts',
    supportFile: 'cypress/support/e2e.ts',
  },
  retries: 0,
  video: false,
  screenshotOnRunFailure: true,
  defaultCommandTimeout: 10000,
})
