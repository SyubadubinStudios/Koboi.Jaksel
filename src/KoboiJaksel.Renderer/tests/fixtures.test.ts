import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { Autopilot } from '../src/combat/Autopilot';
import { GameSim } from '../src/combat/GameSim';
import type { FrameBatch, GameEvent, MissionConfig } from '../src/contracts';
import { mission, run } from './mission';

/**
 * The two halves of the interop contract check each other through files in tests/fixtures:
 * C# writes mission_*.json (MissionConfig) and this suite plays it; this suite writes run_*.jsonl
 * (FrameBatch per line) and the C# suite scores it. Set UPDATE_FIXTURES=1 to regenerate the runs.
 */
const DIR = '../../tests/fixtures';

function record(config: MissionConfig, skill: number): string[] {
  const sim = new GameSim(config), bot = new Autopilot(sim, skill), lines: string[] = [];
  let events: GameEvent[] = [], clock = 0;
  sim.on((e) => { if (e.type === 'game') events.push(e.event); });
  sim.start();
  for (let t = 0; t < 900 && sim.state !== 'complete'; t += 1 / 60) {
    if (sim.state === 'down') sim.revive();
    bot.update(1 / 60); sim.update(1 / 60); clock += 1 / 60;
    const done = (sim.state as string) === 'complete';
    if (clock < 0.066 && !done || !events.length && clock < 1) continue;
    lines.push(JSON.stringify({ events, vitals: sim.vitals() } satisfies FrameBatch)); events = []; clock = 0;
  }
  return lines;
}

describe('interop fixtures', () => {
  const runs: [string, number][] = [['jakarta_sudirman_01', 1], ['jakarta_sudirman_01', 0.55], ['betawi_pasar_malam_04', 1], ['kalimantan_orangutan_16', 1], ['nusantara_glitch_30', 1]];
  it.each(runs)('%s at skill %d is recorded', (id, skill) => {
    const file = `${DIR}/run_${id}_${Math.round(skill * 100)}.jsonl`;
    if (process.env['UPDATE_FIXTURES'] || !existsSync(file)) { mkdirSync(DIR, { recursive: true }); writeFileSync(file, record(mission(id), skill).join('\n') + '\n'); }
    const last = JSON.parse(readFileSync(file, 'utf8').trimEnd().split('\n').at(-1)!) as FrameBatch;
    expect(last.events.at(-1)?.type).toBe('level_complete');
  });

  const missions = ['campaign', 'boss_rush', 'survival', 'coop'].filter((n) => existsSync(`${DIR}/mission_${n}.json`));
  it.skipIf(!missions.length).each(missions)('the C# %s mission is playable', (name) => {
    const config = JSON.parse(readFileSync(`${DIR}/mission_${name}.json`, 'utf8')) as MissionConfig;
    const r = run(config, 1, name === 'survival' ? 60 : 900);
    if (name === 'survival') expect(r.events['survival_wave']).toBeGreaterThan(0); else expect(r.state).toBe('complete');
  });
});
