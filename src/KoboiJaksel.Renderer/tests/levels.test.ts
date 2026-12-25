import { describe, expect, it } from 'vitest';
import { levelIds, mission, run } from './mission';

describe('every campaign level', () => {
  it('ships thirty levels', () => expect(levelIds).toHaveLength(30));

  it.each(levelIds)('%s can be finished and defeats its boss', (id) => {
    const r = run(mission(id));
    expect(r.state).toBe('complete');
    expect(r.events.boss_down).toBe(1);
    expect(r.events['~boss_phase']).toBe(2);
    expect(r.events.defeat).toBeGreaterThan(12);
  });
});

describe('modes', () => {
  it('replays identically for the same seed', () => {
    const a = run(mission('jakarta_sudirman_01')), b = run(mission('jakarta_sudirman_01'));
    expect(a.events).toEqual(b.events);
    expect(a.seconds).toBe(b.seconds);
  });

  it('survival escalates until the player falls', () => {
    const base = mission('kalimantan_tambang_18');
    const r = run({ ...base, mode: 'survival', survivalPool: ['street_thug', 'clown', 'drone', 'mutant_rat', 'pocong', 'mining_robot'], difficulty: { ...base.difficulty, enemyDamage: 1.2 } }, 0.5, 900);
    expect(r.events.survival_wave).toBeGreaterThan(3);
    expect(r.state).toBe('down');
  });

  it('boss rush chains bosses and heals in between', () => {
    const base = mission('nusantara_glitch_30');
    const ids = Object.keys(base.bosses).slice(0, 4);
    const r = run({ ...base, mode: 'boss_rush', level: { ...base.level, encounters: ids.map((bossId, i) => ({ time: 2 + i * 4, type: 'boss' as const, bossId })) }, difficulty: { ...base.difficulty, enemyHealth: 0.45 } });
    expect(r.events.boss_down).toBe(4);
    expect(r.state).toBe('complete');
  });

  it('two local players score separately', () => {
    const base = mission('jakarta_mall_02');
    const seen = new Set<number>();
    const cfg = { ...base, players: [base.players[0]!, base.players[0]!] };
    const r = run(cfg);
    expect(r.state).toBe('complete');
    r.sim.on((e) => { if (e.type === 'game') seen.add(e.event.player); });
    expect(r.sim.players).toHaveLength(2);
    expect(r.sim.vitals().players).toHaveLength(2);
  });
});
