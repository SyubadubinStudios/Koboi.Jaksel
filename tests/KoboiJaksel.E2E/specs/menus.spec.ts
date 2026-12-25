import { expect, menu, open, test } from './game';

test('a new player sees level 1 open and the rest of the story locked', async ({ page }) => {
  await open(page);
  await menu(page, 'Peta cerita');
  await expect(page.locator('.stop')).toHaveCount(30);
  await expect(page.locator('.stop.shut')).toHaveCount(29);
  await expect(page.locator('.ticket h2')).toHaveText('1. Macet Total Sudirman');
});

test('language and settings survive a reload', async ({ page }) => {
  await open(page);
  await page.getByRole('button', { name: 'English' }).click();
  await menu(page, 'Settings');
  await page.getByLabel('Name on the scoreboard').fill('RARA');
  await page.getByLabel('Name on the scoreboard').blur();
  await page.getByLabel('Show FPS').check();
  await page.reload();
  await expect(page.locator('.menu nav')).toContainText('Story map', { timeout: 30_000 });
  await menu(page, 'Settings');
  await expect(page.getByLabel('Name on the scoreboard')).toHaveValue('RARA');
  await expect(page.getByLabel('Show FPS')).toBeChecked();
});

test('menus work with the keyboard alone', async ({ page }) => {
  await open(page);
  await page.locator('.lead').focus();
  await page.keyboard.press('ArrowDown');
  await expect(page.getByRole('button', { name: 'Peta cerita' })).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(page.locator('.map')).toBeVisible();
});

test('credits name the makers and the studio', async ({ page }) => {
  await open(page);
  await page.getByRole('button', { name: 'Kredit' }).click();
  for (const name of ['Ariana Mischa Fadhila', 'Raihanna Feyza Jasmine', 'Syubadubin Studios']) await expect(page.locator('.roll')).toContainText(name);
});

test('a computer without graphics support gets a readable explanation', async ({ page, problems }) => {
  await page.addInitScript(() => {
    Object.defineProperty(navigator, 'gpu', { value: undefined });
    HTMLCanvasElement.prototype.getContext = () => null;
  });
  await page.goto('/');
  const panel = page.locator('.sheet .panel');
  await expect(panel).toContainText('Grafis tidak bisa dijalankan', { timeout: 30_000 });
  await panel.locator('summary').click();
  await expect(panel.locator('pre')).toBeVisible();
  expect(await panel.evaluate((n) => n.scrollWidth <= n.clientWidth)).toBe(true);
  problems.length = 0; // The renderer reports its failure on the console, which is right here.
});

test('no screen scrolls sideways on a phone', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await open(page);
  for (const name of ['Peta cerita', 'Arcade', 'Main bareng', 'Papan skor', 'Pengaturan']) {
    await menu(page, name);
    const wide = await page.evaluate(() => [...document.querySelectorAll('.screen > :not(.route), .ticket, .panel, fieldset')].filter((n) => n.scrollWidth > n.clientWidth + 1 && n.clientWidth > 0).map((n) => n.className || n.tagName));
    expect(wide, name).toEqual([]);
    await page.locator('.strip .back').click();
  }
});
