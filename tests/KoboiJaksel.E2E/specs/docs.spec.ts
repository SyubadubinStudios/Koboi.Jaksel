import { readFileSync } from 'node:fs';
import { bot, expect, menu, open, test } from './game';

// Not a check of behaviour: regenerates the screenshots used by the README and docs from the running game.
const OUT = '../../docs/img', shot = (name: string) => ({ path: `${OUT}/${name}.jpg`, type: 'jpeg' as const, quality: 84 });
/** A save with progress, so the screens have something to show. */
const SAVE = readFileSync(new URL('./docs-profile.json', import.meta.url), 'utf8');

test.beforeEach(async ({ page }) => { await page.addInitScript((s) => { localStorage['koboi.profile'] ??= s; }, SAVE); await open(page); });

test('menus', async ({ page }) => {
  await page.screenshot(shot('menu'));
  for (const [button, name, wait] of [['Peta cerita', 'map', 400], ['Arcade', 'arcade', 400], ['Senjata', 'armory', 2500], ['Album', 'album', 2500], ['Pengaturan', 'settings', 300]] as const) {
    await menu(page, button);
    if (name === 'armory') await page.locator('.good', { hasText: 'Keris Plasma' }).click();
    if (name === 'album') await page.locator('.good', { hasText: 'Ondel-Ondel Titan' }).click();
    await page.mouse.move(640, 5);
    await page.waitForTimeout(wait);
    await page.screenshot(shot(name));
    await page.locator('.strip .back').click();
  }
  await menu(page, 'Bengkel level');
  await page.locator('.cards button').first().click();
  await page.locator('.tick.t-enemy_wave').nth(1).click();
  await page.screenshot(shot('workshop'));
  await page.locator('.strip .back').click();
  await page.getByRole('button', { name: 'Kredit' }).click();
  await page.waitForTimeout(9000);
  await page.screenshot(shot('credits'));
});

test('cabinet', async ({ page }) => {
  await menu(page, 'Ding-dong');
  await page.waitForTimeout(7000);
  await page.screenshot(shot('cabinet'));
});

test('receipt', async ({ page }) => {
  await menu(page, 'Peta cerita');
  await page.locator('.stop').nth(0).click();
  await page.locator('.ticket .go').click();
  await bot(page, 4);
  await expect(page.locator('.stamp')).toBeVisible({ timeout: 60_000 });
  await page.waitForTimeout(800);
  await page.screenshot(shot('receipt'));
});

// Level number and what to show: the first wave after a point on the rail, or the boss.
for (const [level, from] of [[1, 'boss'], [3, 6], [4, 8], [9, 'boss'], [14, 6], [18, 'boss'], [21, 6], [23, 6], [30, 'boss']] as const) {
  test(`level ${level}`, async ({ page }) => {
    await menu(page, 'Peta cerita');
    await page.locator('.stop').nth(level - 1).click();
    await page.locator('.ticket .go').click();
    await expect(page.locator('.hud')).toBeVisible({ timeout: 30_000 });
    await page.evaluate((start) => {
      type Encounter = { type: string; time: number };
      const sim = window.koboi.simulation as unknown as { rail: { time: number }; director: { index: number; list: Encounter[] } }, list = sim.director.list;
      sim.director.index = list.findIndex((e) => (start === 'boss' ? e.type === 'boss' : e.type === 'enemy_wave' && e.time >= start));
      sim.rail.time = list[sim.director.index]!.time - 0.5;
    }, from);
    if (from === 'boss') { await page.waitForTimeout(6500); await page.evaluate(() => window.koboi.autopilot(0.7)); await page.waitForTimeout(1600); }
    else { await page.waitForFunction(() => window.koboi.simulation!.enemies.length > 1, undefined, { timeout: 20_000 }); await page.waitForTimeout(1700); }
    await page.screenshot(shot(`level${String(level).padStart(2, '0')}`));
  });
}
