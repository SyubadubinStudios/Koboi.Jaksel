import { bot, expect, menu, open, test, watch } from './game';

test('clearing level 1 pays out and opens level 2', async ({ page }) => {
  await open(page);
  await page.locator('.lead').click();
  await page.locator('.ticket .go').click();
  await bot(page, 4);
  await expect(page.locator('.receipt')).toBeVisible({ timeout: 50_000 });
  await expect(page.locator('.stamp')).toBeVisible();
  await page.getByRole('button', { name: 'Lanjut ke Mall Madness' }).click();
  await expect(page.locator('.ticket h2')).toHaveText('2. Mall Madness');
  await expect(page.locator('.stop.shut')).toHaveCount(28);
  await expect(page.locator('.purse b')).not.toHaveText('0');
});

test('pausing freezes the mission and quitting returns to the map', async ({ page }) => {
  await open(page);
  await page.locator('.lead').click();
  await page.locator('.ticket .go').click();
  await expect(page.locator('.hud')).toBeVisible({ timeout: 30_000 });
  await page.waitForTimeout(800);
  await page.keyboard.press('Escape');
  await expect(page.locator('.pause')).toBeVisible();
  const clock = () => page.evaluate(() => window.koboi.simulation!.clock);
  const before = await clock();
  await page.waitForTimeout(500);
  expect(await clock()).toBe(before);
  await page.locator('.pause').getByRole('button', { name: 'Akhiri misi' }).click();
  await expect(page.locator('.map')).toBeVisible();
});

test('the WebGL2 fallback renders a mission', async ({ page }) => {
  await open(page);
  await menu(page, 'Pengaturan');
  await page.getByLabel('Pakai WebGL2').check();
  await page.reload();
  await expect(page.locator('.menu')).toBeVisible({ timeout: 30_000 });
  await page.locator('.lead').click();
  await page.locator('.ticket .go').click();
  await expect(page.locator('.hud')).toBeVisible({ timeout: 40_000 });
  expect(await page.evaluate(() => window.koboi.stats().backend)).toBe('webgl2');
});

test('a level made in the workshop can be saved and played', async ({ page }) => {
  await open(page);
  await menu(page, 'Bengkel level');
  await page.locator('.cards button').first().click();
  await page.getByLabel('Nama', { exact: true }).fill('Macet Buatanku');
  await page.getByLabel('Nama', { exact: true }).blur();
  await page.locator('.tick.t-enemy_wave').first().click();
  const placed = page.locator('.placed li'), before = await placed.count();
  await page.locator('.socket').first().click();
  await expect(placed).toHaveCount(before + 1);
  await page.getByRole('button', { name: 'Simpan' }).click();
  await page.getByRole('button', { name: 'Coba main' }).click();
  await expect(page.locator('.hud')).toBeVisible({ timeout: 30_000 });
  await page.reload();
  await expect(page.locator('.menu')).toBeVisible({ timeout: 30_000 });
  await menu(page, 'Bengkel level');
  await expect(page.locator('.cards').first()).toContainText('Macet Buatanku');
});

test('two players share one online match', async ({ page, browser, problems }) => {
  const other = await (await browser.newContext({ reducedMotion: 'reduce' })).newPage();
  watch(other, problems);
  for (const p of [page, other]) { await open(p); await menu(p, 'Main bareng'); }
  await page.getByRole('button', { name: 'Buat ruangan' }).click();
  await other.locator('.code-in').fill((await page.locator('.code').innerText()).trim());
  await other.getByRole('button', { name: 'Gabung' }).click();
  await other.getByRole('button', { name: 'Siap', exact: true }).click();
  await page.getByRole('button', { name: 'Berangkat' }).click();
  await bot(page);
  await expect(other.locator('.hud')).toBeVisible({ timeout: 30_000 });
  await page.waitForTimeout(4000);
  const clock = () => Promise.all([page, other].map((p) => p.evaluate(() => window.koboi.simulation!.clock)));
  const [host, guest] = await clock();
  expect(host).toBeGreaterThan(2);
  expect(Math.abs(host! - guest!)).toBeLessThan(0.8);
  await page.close();
  await expect(other.locator('.coop')).toContainText('Tuan rumah keluar', { timeout: 10_000 });
});
