// Owner: QA/Frontend — FOUND-0009@A0.1; GEO-0301@1.3 alinhou testDir/baseURL/webServer ao app web.
// Keep TypeScript E2E discovery separate from the Python test layers.
export default {
  testDir: "./apps/web/e2e",
  testMatch: "**/*.spec.ts",
  use: {
    baseURL: "http://127.0.0.1:3100",
  },
  webServer: {
    command: "corepack pnpm@11.15.0 --filter @geo-simulation/web exec next dev --hostname 127.0.0.1 --port 3100",
    url: "http://127.0.0.1:3100",
    reuseExistingServer: true,
    timeout: 120000,
  },
};
