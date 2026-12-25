import { defineConfig } from '@playwright/test';

const PORT = 5090;
export default defineConfig({
  testDir: 'specs',
  timeout: 60_000,
  // One GPU: running missions side by side would only measure how slowly they share it.
  workers: 1,
  reporter: [['list']],
  use: {
    baseURL: `http://localhost:${PORT}`,
    channel: 'chrome',
    viewport: { width: 1280, height: 720 },
    contextOptions: { reducedMotion: 'reduce' },
    screenshot: 'only-on-failure',
    launchOptions: { args: ['--enable-unsafe-webgpu', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio', '--autoplay-policy=no-user-gesture-required'] },
  },
  projects: [
    { name: 'game', testIgnore: /docs\.spec/ },
    // Regenerates docs/img: npm run shots
    { name: 'docs', testMatch: /docs\.spec/, timeout: 120_000 },
  ],
  webServer: {
    command: `dotnet run --project ../../src/KoboiJaksel.Server --no-launch-profile -- --urls http://localhost:${PORT} --environment Development --Database test-results/server.db`,
    url: `http://localhost:${PORT}/api/health`,
    reuseExistingServer: true,
    timeout: 180_000,
  },
});
