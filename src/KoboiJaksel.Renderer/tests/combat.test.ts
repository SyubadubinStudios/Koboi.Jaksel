import { Ray, Vector3 } from 'three';
import { describe, expect, it } from 'vitest';
import { GameSim } from '../src/combat/GameSim';
import { pickZone, rayCapsule, type Zone } from '../src/combat/HitTest';
import type { SimEvent } from '../src/combat/SimEvents';
import { WeaponState, affinity } from '../src/combat/Weapons';
import { RailPath } from '../src/camera/RailPath';
import { mission } from './mission';

const zone = (name: Zone['name'], a: number[], b: number[], r: number): Zone => ({ name, ax: a[0]!, ay: a[1]!, az: a[2]!, bx: b[0]!, by: b[1]!, bz: b[2]!, r, index: 0 });
const forward = () => new Ray(new Vector3(0, 1, 0), new Vector3(0, 0, -1));
const step = (s: GameSim, seconds: number) => { for (let t = 0; t < seconds; t += 1 / 60) s.update(1 / 60); };
/** A simulation past its intro with the scripted encounters removed. */
function sandbox(patch = {}): { sim: GameSim; log: SimEvent[] } {
  const m = mission('jakarta_sudirman_01');
  const sim = new GameSim({ ...m, level: { ...m.level, encounters: [{ time: 999, type: 'dialogue' }], collectible: undefined as never }, ...patch });
  const log: SimEvent[] = [];
  sim.on((e) => log.push(e));
  step(sim, 3.4);
  sim.rail.locked = true; step(sim, 1);
  sim.director.frame = sim.rail.frame();
  return { sim, log };
}
const aimAt = (s: GameSim, p: Vector3) => { const q = p.clone().project(s.rail.camera); s.players[0]!.input.x = q.x; s.players[0]!.input.y = q.y; };

describe('hit testing', () => {
  it('hits a capsule head-on and reports the distance', () => expect(rayCapsule(forward(), zone('body', [0, 0.5, -10], [0, 1.5, -10], 0.3))).toBeCloseTo(9.7, 1));
  it('misses beside and behind', () => {
    expect(rayCapsule(forward(), zone('body', [2, 0.5, -10], [2, 1.5, -10], 0.3))).toBe(-1);
    expect(rayCapsule(forward(), zone('body', [0, 0.5, 10], [0, 1.5, 10], 0.3))).toBe(-1);
  });
  it('prefers the head over a torso in front of it', () => {
    const hit = pickZone(forward(), [zone('body', [0, 0.5, -9], [0, 1.5, -9], 0.4), zone('head', [0, 1, -9.5], [0, 1, -9.5], 0.2)]);
    expect(hit?.zone.name).toBe('head');
  });
});

describe('weapons', () => {
  const stats = mission('jakarta_sudirman_01').players[0]!.weapons[0]!;
  it('needs a reload after the last round', () => {
    const w = new WeaponState(stats);
    w.ammo = 0;
    expect(w.ready).toBe(false);
    expect(w.startReload()).toBe(true);
    for (let t = 0; t < stats.reload + 0.1; t += 0.05) w.update(0.05);
    expect(w.ammo).toBe(stats.magazine);
  });
  it('makes spirit rounds strong against spirits only', () => {
    expect(affinity('spirit', 'spirit')).toBe(2);
    expect(affinity('spirit', 'machine')).toBeLessThan(1);
    expect(affinity('none', 'human')).toBe(1);
  });
});

describe('player defence', () => {
  it('takes damage in the open, none in cover, none while dodging', () => {
    const { sim } = sandbox();
    sim.hurt(20, 'dodge');
    expect(sim.health).toBe(80);
    sim.wantCover = true; step(sim, 0.5);
    sim.hurt(20, 'cover');
    expect(sim.health).toBe(80);
    sim.wantCover = false; step(sim, 0.5);
    sim.tryDodge();
    sim.hurt(20, 'dodge');
    expect(sim.health).toBe(80);
  });
  it('breaks cover under sustained fire', () => {
    const { sim, log } = sandbox();
    sim.wantCover = true; step(sim, 0.5);
    for (let i = 0; i < 5; i++) sim.hurt(20, 'cover');
    expect(log.some((e) => e.type === 'cover_broken')).toBe(true);
    step(sim, 0.4);
    expect(sim.inCover).toBe(false);
  });
  it('resumes at full health after a continue', () => {
    const { sim } = sandbox();
    sim.hurt(500, 'cover');
    expect(sim.state).toBe('down');
    sim.revive();
    expect(sim.state).toBe('run');
    expect(sim.health).toBe(sim.maxHealth);
  });
});

describe('enemies and props', () => {
  it('disarms an armed enemy shot in the weapon', () => {
    const { sim, log } = sandbox();
    const e = sim.spawn('hunter_robot', 'center_mid')!;
    step(sim, 2);
    e.damage(5, 'weapon', sim);
    expect(e.disarmed).toBe(true);
    expect(e.state).toBe('stunned');
    expect(log.some((x) => x.type === 'spawn')).toBe(true);
  });
  it('shoots down an enemy where the crosshair points', () => {
    const { sim, log } = sandbox();
    const e = sim.spawn('street_thug', 'center_mid')!;
    step(sim, 1.2);
    for (let i = 0; i < 40 && e.alive; i++) { const z = e.zones[0]!; aimAt(sim, new Vector3(z.ax, z.ay, z.az)); sim.players[0]!.input.pressed = true; step(sim, 0.2); }
    expect(e.alive).toBe(false);
    expect(log.some((x) => x.type === 'game' && x.event.type === 'defeat')).toBe(true);
  });
  it('a gas canister takes nearby enemies with it', () => {
    const { sim } = sandbox();
    const e = sim.spawn('street_thug', 'center_mid')!;
    step(sim, 1.5);
    sim.explode(e.pos.clone(), 4.6, 110, 'blast', 0);
    expect(e.alive).toBe(false);
  });
  it('one-shot-from-death rules: mutator one_hit leaves a single hit point', () => expect(sandbox({ mutators: ['one_hit'] }).sim.maxHealth).toBe(1));
});

describe('duel', () => {
  const duel = () => { const m = mission('jakarta_sudirman_01'); const sim = new GameSim({ ...m, level: { ...m.level, collectible: undefined as never, encounters: [{ time: 0.1, type: 'duel', enemy: 'street_thug' }, { time: 60, type: 'dialogue' }] } }); const log: SimEvent[] = []; sim.on((e) => log.push(e)); step(sim, 3.8); return { sim, log }; };
  it('punishes a false start', () => {
    const { sim, log } = duel();
    expect(sim.director.duelHit()).toBe(false);
    expect(log.find((e) => e.type === 'duel_end')).toMatchObject({ won: false });
    expect(sim.health).toBeLessThan(sim.maxHealth);
  });
  it('rewards a hit after the signal', () => {
    const { sim, log } = duel();
    for (let i = 0; i < 400 && !sim.director.duel?.drawn; i++) sim.update(1 / 60);
    step(sim, 0.2);
    expect(sim.director.duelHit()).toBe(true);
    expect(log.find((e) => e.type === 'duel_end')).toMatchObject({ won: true });
  });
});

describe('rail', () => {
  it('keeps constant speed and level frames', () => {
    const p = new RailPath(mission('papua_es_23').rails['papua_es_23']!);
    const d: number[] = [];
    for (let i = 0; i < 50; i++) d.push(p.point(i / 50).distanceTo(p.point((i + 1) / 50)));
    expect(Math.max(...d) / Math.min(...d)).toBeLessThan(1.15);
    const f = p.frame(0.4);
    expect(f.fwd.y).toBe(0);
    expect(f.fwd.dot(f.right)).toBeCloseTo(0, 5);
  });
  it('branches share their prefix so the switch is seamless', () => {
    const m = mission('jakarta_sudirman_01'), at = m.level.encounters.find((e) => e.type === 'branch')!.time;
    const [l, r] = ['left', 'right'].map((s) => new RailPath(m.rails[`jakarta_sudirman_01_${s}`]!)) as [RailPath, RailPath];
    expect(l.point(at / l.duration).distanceTo(r.point(at / r.duration))).toBeLessThan(0.5);
    expect(l.point(1).distanceTo(r.point(1))).toBeGreaterThan(20);
  });
});
