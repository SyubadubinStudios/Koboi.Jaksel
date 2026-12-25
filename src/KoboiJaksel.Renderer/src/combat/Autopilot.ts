import { Vector3 } from 'three';
import { damp } from '../engine/math';
import type { GameSim, PlayerSim } from './GameSim';

/**
 * Plays the game: attract mode uses it on the arcade cabinet, and the tests use it to prove levels can be finished.
 * Aims like a person (eased, slightly wrong) rather than snapping.
 */
export class Autopilot {
  private readonly v = new Vector3();
  private react = 0;
  private threat: 'dodge' | 'cover' | null = null;
  private hold = 0;
  constructor(private readonly sim: GameSim, private readonly skill = 1) {
    sim.on((e) => {
      if (e.type === 'boss_windup' && e.counter !== 'shoot') this.plan(e.counter, e.attack === 'slam' ? e.seconds + 0.05 : e.seconds - 0.35);
      if (e.type === 'environment' && e.counter !== 'none') this.plan(e.counter, e.seconds - 0.3);
    });
  }
  private plan(kind: 'dodge' | 'cover', wait: number): void { this.threat = kind; this.react = Math.max(0.05, wait); }

  update(dt: number): void {
    const s = this.sim;
    this.hold = Math.max(0, this.hold - dt);
    if (this.threat) {
      this.react -= dt * s.timeScale;
      if (this.react <= 0) { if (this.threat === 'dodge') s.tryDodge(); else this.hold = 1.9; this.threat = null; }
    }
    const imminent = s.enemies.some((e) => e.alive && e.telegraph > 0.86);
    if (imminent && this.skill >= 0.8 && s.dodgeCooldown <= 0) s.tryDodge();
    const lead = s.players[0]!;
    const dry = lead.weapon.reloading > 0.5 && s.enemies.some((e) => e.telegraph > 0.5);
    s.wantCover = this.hold > 0 || dry;
    for (const p of s.players) this.drive(p, dt);
  }

  private drive(p: PlayerSim, dt: number): void {
    const s = this.sim, i = p.input;
    const target = this.pick();
    i.fire = false;
    if (!target) return;
    const q = this.v.copy(target).project(s.rail.camera);
    if (q.z > 1) return;
    const rate = 9 * this.skill;
    i.x = damp(i.x, q.x, rate, dt);
    i.y = damp(i.y, q.y, rate, dt);
    const near = Math.hypot(i.x - q.x, i.y - q.y) < 0.03;
    if (s.director.duel && !s.director.duel.drawn) return;
    if (near) { i.fire = true; i.pressed = p.weapon.ready; }
    if (p.special >= 100 && (s.boss?.open || s.enemies.length > 3)) i.special = true;
  }

  private readonly best = new Vector3();
  private pick(): Vector3 | null {
    const s = this.sim, b = this.best;
    for (const o of s.projectiles) if (o.t > 0.25) return b.copy(o.pos);
    if (s.director.choice?.[0]) return b.copy(s.director.choice[0].pos);
    let score = -Infinity, found = false;
    for (const e of s.enemies) {
      if (!e.hittable) continue;
      const v = e.telegraph * 3 + (e.state === 'rush' || e.state === 'strike' ? 2 : 0) - e.pos.distanceTo(s.rail.camera.position) * 0.04;
      if (v > score) { score = v; found = true; const z = e.zones[this.skill > 0.7 ? 0 : 1]!; b.set((z.ax + z.bx) / 2, (z.ay + z.by) / 2, (z.az + z.bz) / 2); }
    }
    if (found && (score > 1 || !s.boss)) return b;
    if (s.boss?.alive && !s.boss.invulnerable) { const k = s.boss.state === 'finisher' ? Math.max(0, s.boss.marks.indexOf(true)) : 0; return s.boss.weakPosition(k, b); }
    if (found) return b;
    for (const k of s.pickups) return b.copy(k.pos);
    return null;
  }
}
