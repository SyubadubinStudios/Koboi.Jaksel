/**
 * Runs any level without .NET: `npm run play`, then open /?level=jakarta_sudirman_01&bot=1&quality=high.
 * Options: level, bot, quality, webgl, at (seconds along the rail, -1 for the boss), only (encounter type to isolate), survival, speed.
 */
import type { MissionConfig } from '../src/contracts';
import { create } from '../src/index';

const q = new URLSearchParams(location.search), data = (p: string) => fetch(`/@fs/${__CONTENT__}/${p}`).then((r) => r.json());
declare const __CONTENT__: string;
type Named = { id: string };
const flat = <T>(v: unknown): T => JSON.parse(JSON.stringify(v), (_k, x) => (x && typeof x === 'object' && 'id' in x && 'en' in x && Object.keys(x).length === 2 ? x.id : x)) as T;
const index = (list: Named[]) => Object.fromEntries(list.map((x) => [x.id, flat(x)]));

const [enemies, bosses, spawns, weapons] = await Promise.all([data('enemies.json'), data('bosses.json'), data('spawns.json'), data('weapons.json')]);
const guns = index(weapons) as unknown as Record<string, MissionConfig['players'][number]['weapons'][number]>;

async function mission(levelId: string): Promise<MissionConfig> {
  const level = await data(`levels/${levelId}.json`);
  const rails = [level.railPath, ...level.encounters.flatMap((e: { options?: { rail: string }[] }) => e.options?.map((o) => o.rail) ?? [])] as string[];
  return {
    missionId: 'harness', mode: 'campaign', seed: Number(q.get('seed') ?? 77), language: 'id', level: flat(level), spawns: index(spawns) as never, enemies: index(enemies) as never, bosses: index(bosses) as never,
    rails: Object.fromEntries(await Promise.all(rails.map(async (r) => [r, await data(`rails/${r}.json`)]))), environment: await data(`environments/${level.environment}.json`),
    players: [{ character: 'jaka', special: 'jaksel_mode', maxHealth: 100, headshotBonus: 1.05, spiritBonus: 1, fearResist: 0.15, coverBonus: 1, weapons: (q.get('guns') ?? 'bang_jago,cabe_rawit,ketoprak_blaster').split(',').map((w) => guns[w]!) }],
    difficulty: { enemyDamage: 1, enemyAccuracy: 0.8, enemyHealth: 1, telegraph: 1, attackers: 2 }, mutators: (q.get('mut') ?? '').split(',').filter(Boolean), autopilot: q.get('bot') === '1',
    ...(q.has('survival') ? { survivalPool: ['street_thug', 'clown', 'drone'] } : {}),
  };
}
const hud = document.getElementById('hud')!;
const host = { invokeMethodAsync: async (m: string, ...a: unknown[]) => { if (m === 'OnFrame') { const v = JSON.parse(a[0] as string).vitals; hud.textContent = JSON.stringify({ ...game.stats(), hp: v.health, prog: v.progress, boss: v.boss }, null, 1); } } };
const game = await create(document.getElementById('game')!, host, JSON.stringify({ quality: q.get('quality') ?? 'medium', forceWebGL: q.get('webgl') === '1', dynamicResolution: q.get('dyn') !== '0', showFps: true }), '/assets');
Object.assign(window, { game });
game.speed = Number(q.get('speed') ?? 1);
if (q.has('preview')) { const [k, m, r, h] = q.get('preview')!.split(','); await game.showPreview(k as 'boss', m!, (r ?? 'humanoid') as 'quad', Number(h ?? 1.8)); }
/** Start a level and jump `at` seconds along its rail, or straight to its boss with -1. Screenshot scripts call this. */
async function play(levelId: string, at = 0): Promise<void> {
  const only = at < 0 ? 'boss' : q.get('only'), config = await mission(levelId), picked = config.level.encounters.filter((e) => e.type === only);
  if (only) { config.level = { ...config.level, encounters: picked }; at = picked[0]!.time - 0.5; }
  await game.startMission(JSON.stringify(config));
  if (at) game.simulation!.rail.time = at;
}
Object.assign(window, { play });
if (!q.has('preview')) await play(q.get('level') ?? 'jakarta_sudirman_01', Number(q.get('at') ?? 0));
document.title = 'ready';
