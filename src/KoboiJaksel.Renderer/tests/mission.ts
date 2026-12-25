import { readFileSync, readdirSync } from 'node:fs';
import type { LevelDef, MissionConfig } from '../src/contracts';
import { Autopilot } from '../src/combat/Autopilot';
import { GameSim } from '../src/combat/GameSim';
import type { SimEvent } from '../src/combat/SimEvents';

const DATA = new URL('../../KoboiJaksel.Content/Data/', import.meta.url);
const json = <T>(p: string): T => JSON.parse(readFileSync(new URL(p, DATA), 'utf8')) as T;
type Named = { id: string; name: unknown };
const flat = <T>(v: T): T => JSON.parse(JSON.stringify(v), (_k, x) => (x && typeof x === 'object' && 'id' in x && 'en' in x && Object.keys(x).length === 2 ? x.id : x)) as T;
const index = <T extends Named>(list: T[]) => Object.fromEntries(list.map((x) => [x.id, flat(x)]));

const enemies = index(json<Named[]>('enemies.json')) as unknown as MissionConfig['enemies'];
const bosses = index(json<Named[]>('bosses.json')) as unknown as MissionConfig['bosses'];
const spawns = Object.fromEntries(json<{ id: string }[]>('spawns.json').map((s) => [s.id, s])) as unknown as MissionConfig['spawns'];
const weapons = index(json<Named[]>('weapons.json')) as unknown as Record<string, MissionConfig['players'][number]['weapons'][number]>;
export const levelIds = readdirSync(new URL('levels/', DATA)).map((f) => f.replace('.json', ''));

/** Mirrors KoboiJaksel.Gameplay.MissionFactory closely enough for simulation tests. */
export function mission(levelId: string, patch: Partial<MissionConfig> = {}): MissionConfig {
  const level = flat(json<LevelDef>(`levels/${levelId}.json`));
  const ids = [level.railPath, ...level.encounters.flatMap((e) => e.options?.map((o) => o.rail) ?? [])];
  const boost = 1 + (level.number - 1) * 0.02;
  return {
    missionId: 'test', mode: 'campaign', seed: 77, language: 'id', level, spawns, enemies, bosses,
    rails: Object.fromEntries(ids.map((id) => [id, json(`rails/${id}.json`)])),
    environment: json(`environments/${level.environment}.json`),
    players: [{ character: 'jaka', special: 'jaksel_mode', maxHealth: 100, headshotBonus: 1.05, spiritBonus: 1, fearResist: 0.15, coverBonus: 1,
      weapons: ['bang_jago', 'cabe_rawit', 'ketoprak_blaster'].map((w) => ({ ...weapons[w]!, damage: weapons[w]!.damage * boost })) }],
    difficulty: { enemyDamage: 1, enemyAccuracy: 0.8, enemyHealth: 1, telegraph: 1, attackers: 2 }, mutators: [], ...patch,
  };
}

export interface RunResult { state: string; seconds: number; downs: number; events: Record<string, number>; health: number; sim: GameSim; }
export function run(config: MissionConfig, skill = 1, limit = 900): RunResult {
  const sim = new GameSim(config), bot = new Autopilot(sim, skill), events: Record<string, number> = {};
  let downs = 0;
  sim.on((e: SimEvent) => { const k = e.type === 'game' ? e.event.type : `~${e.type}`; events[k] = (events[k] ?? 0) + 1; });
  sim.start();
  const dt = 1 / 60;
  let t = 0;
  for (; t < limit && sim.state !== 'complete'; t += dt) {
    if (sim.state === 'down') { downs++; if (config.survivalPool) break; sim.revive(); }
    bot.update(dt);
    sim.update(dt);
  }
  return { state: sim.state, seconds: Math.round(t), downs, events, health: sim.health, sim };
}
