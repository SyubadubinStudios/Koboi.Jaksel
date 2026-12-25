import { expect, test as base, type Page } from '@playwright/test';

/** The part of the renderer that `bridge.js` exposes as `window.koboi`. */
interface Koboi { autopilot(skill?: number): void; speed: number; simulation: { clock: number; enemies: unknown[] } | null; stats(): Record<string, unknown>; }
declare global { interface Window { koboi: Koboi } }

/** Fails a test on any page error or console error, so a broken screen cannot pass by accident. */
export const test = base.extend<{ problems: string[] }>({
  problems: [async ({ page }, use) => {
    const problems: string[] = [];
    watch(page, problems);
    await use(problems);
    expect(problems).toEqual([]);
  }, { auto: true }],
});
export { expect };

export function watch(page: Page, problems: string[]): void {
  page.on('pageerror', (e) => problems.push(e.message));
  page.on('console', (m) => { if (m.type() === 'error') problems.push(m.text()); });
}
export async function open(page: Page): Promise<void> { await page.goto('/'); await expect(page.locator('.menu')).toBeVisible({ timeout: 30_000 }); }
export const menu = (page: Page, name: string) => page.locator('.menu nav').getByRole('button', { name, exact: true }).click();
/** Lets the built-in bot play from here. */
export async function bot(page: Page, speed = 1): Promise<void> {
  await expect(page.locator('.hud')).toBeVisible({ timeout: 30_000 });
  await page.evaluate((s) => { window.koboi.autopilot(); window.koboi.speed = s; }, speed);
}
