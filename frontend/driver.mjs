/**
 * Playwright driver for the CV Sports Analytics Electron app.
 * Run from: frontend/
 *   node driver.mjs
 */
import { _electron as electron } from 'playwright-core';
import { join, dirname } from 'path';
import { fileURLToPath } from 'url';
import { mkdirSync } from 'fs';

const __dirname = dirname(fileURLToPath(import.meta.url));
const SHOT_DIR = process.env.SCREENSHOT_DIR || '/tmp/cv-shots';
mkdirSync(SHOT_DIR, { recursive: true });

const electronBin = join(
  __dirname,
  'node_modules/electron/dist/Electron.app/Contents/MacOS/Electron'
);

console.log('Launching Electron app…');
const app = await electron.launch({
  executablePath: electronBin,
  args: [__dirname],
  timeout: 30_000,
});

// Wait for the main window to load the renderer bundle
const win = await app.firstWindow();
await win.waitForLoadState('domcontentloaded');

// Give the WebSocket a moment to connect and receive first frames
console.log('Waiting for live feed to appear…');
try {
  await win.waitForSelector('.video-frame', { timeout: 15_000 });
  console.log('Live video frame detected.');
} catch {
  console.log('No video frame yet — taking screenshot of current state anyway.');
}

// Screenshot 1: initial dashboard state
const shot1 = join(SHOT_DIR, '01-dashboard.png');
await win.screenshot({ path: shot1, fullPage: false });
console.log('Screenshot saved:', shot1);

// Wait another 3 s for analytics to populate, then take second shot
await new Promise(r => setTimeout(r, 3000));
const shot2 = join(SHOT_DIR, '02-dashboard-live.png');
await win.screenshot({ path: shot2, fullPage: false });
console.log('Screenshot saved:', shot2);

// Read analytics values from the DOM
const analytics = await win.evaluate(() => {
  const text = sel => document.querySelector(sel)?.textContent?.trim() ?? '—';
  return {
    status:     text('.status-label'),
    speed:      text('.speed-value'),
    distance:   text('.distance-value'),
    prediction: text('.prediction-badge'),
    detector:   text('.detector-status'),
    frame:      text('.frame-value'),
  };
});
console.log('\n=== Live Analytics ===');
for (const [k, v] of Object.entries(analytics)) {
  console.log(`  ${k.padEnd(12)}: ${v}`);
}

await app.close();
console.log('\nDone.');
