import { Vector3 } from 'three';
import type { BossAttack, BossDef, BossPhaseDef } from '../contracts';
import type { GameSim } from '../combat/GameSim';
import type { Zone } from '../combat/HitTest';
import { clamp01, damp } from '../engine/math';
import { RailPath, type RailFrame } from '../camera/RailPath';

export type BossState = 'intro' | 'idle' | 'windup' | 'attack' | 'open' | 'shift' | 'finisher' | 'defeated';
/** What the player should do about each attack; also shown as the on-screen hint. */
export const BOSS_COUNTER: Record<BossAttack, 'shoot' | 'dodge' | 'cover'> = {
  volley: 'shoot', slam: 'dodge', sweep: 'cover', beam: 'cover', summon: 'shoot', charge: 'shoot', scream: 'cover', rain: 'shoot',
};
const WINDUP: Record<BossAttack, number> = { volley: 1.2, slam: 1.7, sweep: 1.6, beam: 1.8, summon: 1.2, charge: 2.8, scream: 1.7, rain: 1.3 };
const ACTIVE: Record<BossAttack, number> = { volley: 1.8, slam: 0.7, sweep: 0.8, beam: 1.6, summon: 0.8, charge: 0.7, scream: 1, rain: 2.4 };
const FINISHER_TIME = 5;

export class Boss {
  readonly pos = new Vector3();
  private readonly anchor = new Vector3();
  state: BossState = 'intro';
  stateTime = 0;
  phase = 0;
  hp: number;
  readonly maxHp: number;
  yaw = 0;
  flash = 0;
  attack: BossAttack | null = null;
  telegraph = 0;
  /** Finisher targets still standing. */
  marks: boolean[] = [];
  private length = 2.6;
  private step = 0;
  private emitted = 0;
  private interruptDamage = 0;
  private finisherFails = 0;
  private lateral = 0;
  readonly zones: Zone[] = [];

  constructor(readonly def: BossDef, readonly frame: RailFrame, hpScale: number) {
    this.maxHp = this.hp = def.hp * hpScale;
    RailPath.place(frame, 0, def.hover ?? 0, def.distance, this.anchor);
    this.pos.copy(this.anchor);
    this.yaw = Math.atan2(frame.pos.x - this.pos.x, frame.pos.z - this.pos.z);
    this.buildZones();
  }

  get alive(): boolean { return this.state !== 'defeated'; }
  get phaseDef(): BossPhaseDef { return this.def.phases[this.phase]!; }
  get open(): boolean { return this.state === 'open'; }
  get invulnerable(): boolean { return this.state === 'intro' || this.state === 'shift' || this.state === 'defeated'; }
  /** HP at which the current phase ends. */
  private get floor(): number {
    let left = 1;
    for (let i = 0; i <= this.phase; i++) left -= this.def.phases[i]!.share;
    return Math.max(0, left) * this.maxHp;
  }

  private set(s: BossState, length: number): void { this.state = s; this.stateTime = 0; this.length = length; this.emitted = 0; this.telegraph = 0; }

  private buildZones(): void {
    const h = this.def.height;
    this.zones.length = 0;
    const mk = (name: Zone['name'], r: number, index = 0): Zone => ({ name, ax: 0, ay: 0, az: 0, bx: 0, by: 0, bz: 0, r, index });
    this.phaseDef.weakPoints.forEach((w, i) => this.zones.push(mk('weak', w.radius, i)));
    this.zones.push(mk('body', h * 0.17), mk('body', h * 0.12, 1));
    this.refresh();
  }

  private refresh(): void {
    const s = Math.sin(this.yaw), c = Math.cos(this.yaw), h = this.def.height, p = this.pos;
    let i = 0;
    for (const w of this.phaseDef.weakPoints) {
      const z = this.zones[i]!, [x, y, d] = w.at;
      z.ax = z.bx = p.x + x * c + d * s; z.az = z.bz = p.z - x * s + d * c; z.ay = z.by = p.y + y;
      z.r = this.state === 'finisher' && !this.marks[i] ? 0 : w.radius;
      i++;
    }
    const torso = this.zones[i]!, low = this.zones[i + 1]!;
    torso.ax = torso.bx = low.ax = low.bx = p.x; torso.az = torso.bz = low.az = low.bz = p.z;
    torso.ay = p.y + h * 0.5; torso.by = p.y + h * 0.85; low.ay = p.y + h * 0.08; low.by = p.y + h * 0.45;
  }

  /** World position of weak point `i` in the current phase. */
  weakPosition(i: number, out: Vector3): Vector3 { const z = this.zones[i]!; return out.set(z.ax, z.ay, z.az); }

  update(dt: number, sim: GameSim): void {
    this.flash = Math.max(0, this.flash - dt * 7);
    this.stateTime += dt;
    const p = this.phaseDef;
    const idle = this.state === 'idle' || this.state === 'windup' || this.state === 'attack';
    this.lateral = damp(this.lateral, idle ? Math.sin(sim.clock * 0.55) * 2.4 : 0, 1.6, dt);
    let z = 0;
    if (this.state === 'attack' && this.attack === 'charge') z = -Math.sin(clamp01(this.stateTime / this.length) * Math.PI) * this.def.distance * 0.6;
    this.pos.copy(this.anchor).addScaledVector(this.frame.right, this.lateral).addScaledVector(this.frame.fwd, z);
    if (this.def.hover) this.pos.y += Math.sin(sim.clock * 1.6) * 0.3;
    this.refresh();

    switch (this.state) {
      case 'intro': if (this.stateTime > this.length) this.set('idle', 0.6); break;
      case 'idle':
        if (this.stateTime > this.length) {
          this.attack = p.attacks[this.step++ % p.attacks.length]!;
          this.interruptDamage = 0;
          this.set('windup', (WINDUP[this.attack] * sim.telegraph(1)) / p.tempo);
          sim.emit({ type: 'boss_windup', attack: this.attack, counter: BOSS_COUNTER[this.attack], seconds: this.length });
        }
        break;
      case 'windup':
        this.telegraph = clamp01(this.stateTime / this.length);
        if (this.stateTime > this.length) { this.set('attack', ACTIVE[this.attack!]); sim.emit({ type: 'boss_attack', attack: this.attack! }); }
        break;
      case 'attack':
        this.runAttack(sim);
        if (this.stateTime > this.length) this.set('open', p.open);
        break;
      case 'open': if (this.stateTime > this.length) this.set('idle', 0.7 / p.tempo); break;
      case 'shift':
        if (this.stateTime > this.length) this.set('idle', 0.4);
        break;
      case 'finisher':
        this.telegraph = clamp01(this.stateTime / FINISHER_TIME);
        if (this.stateTime > FINISHER_TIME) {
          this.finisherFails++;
          this.hp = this.maxHp * 0.06;
          sim.emit({ type: 'finisher_failed' });
          this.set('idle', 0.6);
        }
        break;
      case 'defeated': break;
    }
  }

  private runAttack(sim: GameSim): void {
    const a = this.attack!, k = this.stateTime / this.length, d = this.def.damage;
    const every = (n: number, fn: (i: number) => void) => { while (this.emitted < n && k >= this.emitted / n) fn(this.emitted++); };
    switch (a) {
      case 'volley': every(5 + this.phase, (i) => sim.bossProjectile(this, (i % 2 ? 1 : -1) * (0.8 + (i % 3) * 0.7), d * 0.6)); break;
      case 'rain': every(6 + this.phase, (i) => sim.bossProjectile(this, ((i * 7) % 5) - 2, d * 0.55, true)); break;
      case 'summon': every(2 + this.phase, () => sim.bossSummon(this)); break;
      case 'beam': every(4, () => sim.hurt(d * 0.4, 'cover')); break;
      case 'slam': case 'charge': if (k > 0.45) every(1, () => sim.hurt(d, 'dodge')); break;
      case 'sweep': if (k > 0.4) every(1, () => sim.hurt(d * 0.9, 'cover')); break;
      case 'scream': if (k > 0.2) every(1, () => { sim.addFear(0.35); sim.hurt(d * 0.5, 'cover'); }); break;
    }
  }

  /** Returns the damage actually dealt (0 when deflected). */
  damage(amount: number, zone: Zone, sim: GameSim): number {
    if (this.invulnerable) return 0;
    if (this.state === 'finisher') {
      if (zone.name !== 'weak' || !this.marks[zone.index]) return 0;
      this.marks[zone.index] = false;
      this.flash = 1;
      sim.emit({ type: 'finisher_mark', index: zone.index, left: this.marks.filter(Boolean).length });
      if (!this.marks.some(Boolean)) this.defeat(sim, true);
      return amount;
    }
    const dealt = amount * (zone.name === 'weak' ? (this.open ? 2.2 : 1) : this.open ? 0.4 : 0.15);
    this.hp -= dealt;
    this.flash = zone.name === 'weak' ? 1 : 0.35;
    if (this.state === 'windup' && zone.name === 'weak' && this.attack === 'charge') {
      this.interruptDamage += dealt;
      if (this.interruptDamage > this.maxHp * 0.035) { sim.emit({ type: 'boss_interrupted' }); this.set('open', this.phaseDef.open * 1.3); }
    }
    const last = this.phase === this.def.phases.length - 1;
    if (this.hp <= this.floor) {
      if (!last) {
        this.hp = this.floor;
        this.phase++;
        this.step = 0;
        this.set('shift', 2.4);
        this.buildZones();
        sim.emit({ type: 'boss_phase', boss: this, phase: this.phase });
      } else if (this.def.finisher && this.finisherFails < 2) {
        this.hp = 1;
        this.marks = this.phaseDef.weakPoints.map(() => true);
        this.set('finisher', FINISHER_TIME);
        sim.emit({ type: 'finisher_start', count: this.marks.length });
      } else this.defeat(sim, false);
    }
    return dealt;
  }

  private defeat(sim: GameSim, perfect: boolean): void {
    this.hp = 0;
    this.set('defeated', 3);
    sim.bossDefeated(this, perfect);
  }

  /** Co-op guests copy the host's boss instead of simulating it. */
  mirror(state: BossState, stateTime: number, phase: number, hp: number, telegraph: number, attack: BossAttack | '', marks: boolean[]): void {
    this.state = state; this.stateTime = stateTime; this.hp = hp; this.telegraph = telegraph; this.attack = attack || null; this.marks = marks;
    if (phase !== this.phase) { this.phase = phase; this.buildZones(); }
  }
  follow(dt: number): void { this.stateTime += dt; this.flash = Math.max(0, this.flash - dt * 7); this.refresh(); }

  stagger(seconds: number): void { if (this.state === 'idle' || this.state === 'windup' || this.state === 'attack') this.set('open', seconds); }
}
