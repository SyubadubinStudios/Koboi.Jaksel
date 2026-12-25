import { readdirSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { INSTRUMENTS, THEMES, notesAt } from '../src/audio/music';
import { SFX } from '../src/audio/sfx';
import { RailPath } from '../src/camera/RailPath';
import { Autopilot } from '../src/combat/Autopilot';
import { GameSim } from '../src/combat/GameSim';
import { TARGETS, applyHomography, homography } from '../src/input/calibration';
import { ReplicaSim, SnapshotWriter } from '../src/net/Replica';
import { holdFrames, placeKits } from '../src/scenes/placement';
import { mission } from './mission';

const LEVELS = readdirSync('../KoboiJaksel.Content/Data/levels').map((f) => f.replace('.json', ''));
const size = () => ({ halfX: 1, halfZ: 1, height: 3 });

describe('placement', () => {
  it.each(LEVELS)('%s is deterministic and keeps the arena readable', (id) => {
    const c = mission(id), path = new RailPath(c.rails[c.level.railPath]!);
    const a = placeKits(c, path, size), b = placeKits(c, path, size);
    expect(a.kits.length).toBeGreaterThan(20);
    expect(a.kits.map((k) => k.pos.toArray())).toEqual(b.kits.map((k) => k.pos.toArray()));
    expect(a.kits.every((k) => [k.pos.x, k.pos.y, k.pos.z, k.yaw, k.scale].every(Number.isFinite))).toBe(true);
    expect(holdFrames(c, path).length).toBeGreaterThan(0);
  });
});

describe('light gun calibration', () => {
  it('maps the four measured corners back to the targets', () => {
    const measured = [[0.12, 0.09], [0.93, 0.14], [0.88, 0.91], [0.07, 0.86]] as [number, number][];
    const h = homography(measured.flat())!;
    measured.forEach(([x, y], i) => { const [u, v] = applyHomography(h, x, y); expect(u).toBeCloseTo(TARGETS[i]![0]!, 5); expect(v).toBeCloseTo(TARGETS[i]![1]!, 5); });
  });
});

describe('co-op replica', () => {
  it('mirrors enemies, boss and players of the host after a JSON round trip', () => {
    const c = mission('jakarta_sudirman_01', { autopilot: true }), host = new GameSim(c), guest = new ReplicaSim(mission('jakarta_sudirman_01')), writer = new SnapshotWriter(host), bot = new Autopilot(host);
    let bosses = 0, enemies = 0;
    for (let i = 0; i < 60 * 260 && host.state !== 'complete'; i++) {
      bot.update(1 / 60); host.update(1 / 60);
      if (i % 4 === 0) guest.apply(JSON.parse(JSON.stringify(writer.take())));
      guest.update(1 / 60);
      if (i % 240 !== 0) continue;
      const alive = host.enemies.filter((e) => e.alive).map((e) => e.uid).sort();
      enemies += alive.length;
      expect(guest.enemies.filter((e) => e.alive).map((e) => e.uid).sort()).toEqual(alive);
      expect(guest.health).toBeCloseTo(host.health, 0);
      if (host.boss) { bosses++; expect(guest.boss?.def.id).toBe(host.boss.def.id); }
    }
    expect(enemies).toBeGreaterThan(5);
    expect(bosses).toBeGreaterThan(0);
  });
});

describe('audio', () => {
  it('every theme used by a level exists and only plays known instruments', () => {
    const used = new Set(LEVELS.map((id) => mission(id).level.music));
    for (const m of used) expect(THEMES, m).toHaveProperty(m);
    for (const [name, th] of Object.entries(THEMES)) {
      for (const l of th.layers) { expect(INSTRUMENTS, `${name}/${l.inst}`).toHaveProperty(l.inst); for (const b of l.bars) expect(b, `${name}/${l.inst}`).toHaveLength(16); }
      for (let i = 0; i < 4; i++) { let n = 0; for (let bar = 0; bar < 4; bar++) for (let s = 0; s < 16; s++) for (const x of notesAt(th, bar, s, i)) { n++; expect(x.note).toBeGreaterThan(20); expect(x.note).toBeLessThan(110); } expect(n, `${name} intensity ${i}`).toBeGreaterThan(4); }
    }
  });
  it('renders every effect and instrument without silence, NaN or clipping', () => {
    for (const [name, f] of [...Object.entries(SFX), ...Object.entries(INSTRUMENTS).map(([k, v]) => [k, v.build] as const)]) {
      let peak = 0; for (const v of f()) peak = Number.isFinite(v) ? Math.max(peak, Math.abs(v)) : NaN;
      expect(peak, name).toBeGreaterThan(0.02); expect(peak, name).toBeLessThanOrEqual(1.35);
    }
  });
});
