import { Vector3 } from 'three';
import type { Archetype, EnemyDef, SpawnSocket } from '../contracts';
import type { GameSim } from '../combat/GameSim';
import type { Zone, ZoneName } from '../combat/HitTest';
import { clamp01, damp, wrapAngle } from '../engine/math';
import { RailPath, type RailFrame } from '../camera/RailPath';

export type EnemyState = 'enter' | 'idle' | 'aim' | 'attack' | 'rush' | 'strike' | 'cover' | 'move' | 'reload' | 'stunned' | 'flee' | 'defeated';

/** Base utility of each action. Situation multiplies these; the best score (with a little noise) wins. */
const WEIGHTS: Record<Archetype, { attack: number; cover: number; move: number; idle: number }> = {
  grunt: { attack: 1, cover: 0.8, move: 0.45, idle: 0.3 },
  rusher: { attack: 1.5, cover: 0.1, move: 0.2, idle: 0.1 },
  sniper: { attack: 1, cover: 1, move: 0.15, idle: 0.35 },
  tank: { attack: 1.1, cover: 0, move: 0.2, idle: 0.4 },
  flanker: { attack: 0.9, cover: 0.5, move: 1.1, idle: 0.1 },
  summoner: { attack: 0.9, cover: 0.3, move: 0.5, idle: 0.4 },
  teleporter: { attack: 0.95, cover: 0, move: 1.15, idle: 0.2 },
  flyer: { attack: 1, cover: 0, move: 0.9, idle: 0.2 },
  trickster: { attack: 0.95, cover: 0.4, move: 0.9, idle: 0.55 },
};
const TELEGRAPH: Record<Archetype, number> = {
  grunt: 1.7, rusher: 0.75, sniper: 2.3, tank: 2, flanker: 1.45, summoner: 1.9, teleporter: 1.5, flyer: 1.6, trickster: 1.55,
};

function humanoidZones(h: number, armed: boolean, hover: boolean): Zone[] {
  const z = (name: ZoneName, a: number[], b: number[], r: number, index = 0): Zone =>
    ({ name, ax: a[0]!, ay: a[1]!, az: a[2]!, bx: b[0]!, by: b[1]!, bz: b[2]!, r, index });
  const list = [
    z('head', [0, h * 0.92, 0], [0, h * 0.92, 0], h * 0.1),
    z('body', [0, h * 0.5, 0], [0, h * 0.78, 0], h * 0.145),
    z('arm', [h * 0.17, h * 0.78, 0], [h * 0.22, h * 0.48, 0], h * 0.055, 0),
    z('arm', [-h * 0.17, h * 0.78, 0], [-h * 0.22, h * 0.48, 0], h * 0.055, 1),
  ];
  if (hover) list.push(z('body', [0, h * 0.42, 0], [0, h * 0.1, 0], h * 0.1));
  else list.push(z('leg', [h * 0.07, h * 0.45, 0], [h * 0.08, h * 0.04, 0], h * 0.07, 0), z('leg', [-h * 0.07, h * 0.45, 0], [-h * 0.08, h * 0.04, 0], h * 0.07, 1));
  if (armed) list.push(z('weapon', [-h * 0.2, h * 0.6, h * 0.24], [-h * 0.2, h * 0.6, h * 0.24], h * 0.075));
  return list;
}
function quadZones(h: number): Zone[] {
  const l = h * 1.5;
  return [
    { name: 'head', ax: 0, ay: h * 0.8, az: l * 0.5, bx: 0, by: h * 0.8, bz: l * 0.5, r: h * 0.26, index: 0 },
    { name: 'body', ax: 0, ay: h * 0.62, az: l * 0.3, bx: 0, by: h * 0.6, bz: -l * 0.4, r: h * 0.3, index: 0 },
    { name: 'leg', ax: h * 0.2, ay: h * 0.35, az: l * 0.3, bx: h * 0.2, by: 0, bz: l * 0.3, r: h * 0.12, index: 0 },
    { name: 'leg', ax: -h * 0.2, ay: h * 0.35, az: l * 0.3, bx: -h * 0.2, by: 0, bz: l * 0.3, r: h * 0.12, index: 1 },
  ];
}

export class Enemy {
  readonly pos = new Vector3();
  readonly home = new Vector3();
  private readonly goal = new Vector3();
  state: EnemyState = 'enter';
  stateTime = 0;
  hp: number;
  yaw = 0;
  /** 0 = ducked behind its cover, 1 = fully exposed. */
  exposure = 1;
  /** 0..1 while aiming; drives the traffic-light telegraph. */
  telegraph = 0;
  /** 0..1 visibility for fading spirits. */
  opacity = 1;
  disarmed = false;
  slow = 0;
  burn = 0;
  frozen = 0;
  flash = 0;
  wave = 0;
  attacks = 0;
  readonly zones: Zone[];
  private readonly local: Zone[];
  private exposedFor = 0;
  private stateLength = 1;
  private token = false;
  private summoned = 0;
  removed = false;
  stolen = 0;

  constructor(readonly uid: number, readonly def: EnemyDef, readonly socket: SpawnSocket, readonly frame: RailFrame, hpScale: number, readonly scale: number) {
    this.hp = def.hp * hpScale;
    this.local = def.rig === 'quad' ? quadZones(def.height * scale) : humanoidZones(def.height * scale, !!def.armed, !!def.hover);
    this.zones = this.local.map((z) => ({ ...z }));
    const [x, y, z] = socket.at;
    RailPath.place(frame, x, def.hover ? Math.max(y, def.hover) : y, z, this.home);
    this.pos.copy(this.home);
    switch (socket.entry) {
      case 'walk': this.pos.addScaledVector(frame.right, Math.sign(x || 1) * 5); break;
      case 'rise': this.pos.y -= def.height * scale * 1.1; break;
      case 'drop': this.pos.y += 7; break;
      case 'fly': this.pos.y += 5; this.pos.addScaledVector(frame.fwd, 9); break;
      case 'fade': this.opacity = 0; break;
    }
    this.goal.copy(this.home);
    this.face(frame.pos, 1);
    this.refreshZones();
  }

  get alive(): boolean { return this.state !== 'defeated'; }
  /** Ducked enemies are shielded by their cover prop. */
  get hittable(): boolean { return this.alive && this.exposure > 0.35 && this.opacity > 0.25; }
  get height(): number { return this.def.height * this.scale; }

  private set(state: EnemyState, length = 1): void { this.state = state; this.stateTime = 0; this.stateLength = length; if (state !== 'aim') this.telegraph = 0; }
  private release(sim: GameSim): void { if (this.token) { this.token = false; sim.attackers--; } }

  face(p: Vector3, k: number): void {
    const want = Math.atan2(p.x - this.pos.x, p.z - this.pos.z);
    this.yaw += wrapAngle(want - this.yaw) * k;
  }

  update(dt: number, sim: GameSim): void {
    this.flash = Math.max(0, this.flash - dt * 6);
    this.stateTime += dt;
    if (!this.alive) { if (this.stateTime > 1.6) this.removed = true; return; }
    if (this.burn > 0) {
      this.burn -= dt;
      this.hp -= dt * 9;
      if (this.hp <= 0) { sim.defeat(this, 'body', 0); return; }
    }
    this.slow = Math.max(0, this.slow - dt);
    if (this.frozen > 0) { this.frozen -= dt; return; }
    const k = this.slow > 0 ? 0.45 : 1;
    const t = dt * k;
    const d = this.def;
    const eye = sim.rail.camera.position;
    this.face(eye, 1 - Math.exp(-8 * dt));
    this.opacity = damp(this.opacity, 1, 3, dt);
    this.exposedFor = this.exposure > 0.6 ? this.exposedFor + dt : 0;

    switch (this.state) {
      case 'enter':
        if (this.approach(this.goal, Math.max(3.2, d.speed * 1.5), t) || this.stateTime > 4) { this.pos.copy(this.home); this.set('idle', sim.rng.range(0.25, 0.7)); }
        break;
      case 'idle':
        this.exposure = damp(this.exposure, 1, 9, dt);
        if (this.stateTime > this.stateLength) this.decide(sim);
        break;
      case 'aim': {
        this.exposure = damp(this.exposure, 1, 12, dt);
        this.telegraph = clamp01(this.stateTime / this.stateLength);
        if (this.stateTime >= this.stateLength) { this.set('attack', 0.55); this.attacks++; sim.enemyAttack(this); }
        break;
      }
      case 'attack':
        if (this.stateTime > this.stateLength) { this.release(sim); this.decide(sim, true); }
        break;
      case 'rush': {
        const f = sim.rail.frame();
        RailPath.place(f, Math.sign(this.socket.at[0] || 1) * 0.55, d.hover ? 1 : 0, 2.1 + this.height * 0.25, this.goal);
        if (this.approach(this.goal, d.speed * 2.1, t)) this.set('strike', sim.telegraph(TELEGRAPH.rusher));
        break;
      }
      case 'strike':
        this.telegraph = clamp01(this.stateTime / this.stateLength);
        if (this.stateTime >= this.stateLength) {
          this.attacks++;
          this.telegraph = 0;
          sim.enemyStrike(this);
          this.release(sim);
          if (!this.alive) return;
          if (d.attack === 'steal') { this.goal.copy(this.home).addScaledVector(this.frame.fwd, 14); this.set('flee', 6); }
          else { this.goal.copy(this.home); this.set('move', 4); }
        }
        break;
      case 'cover':
        this.exposure = damp(this.exposure, 0, 10, dt);
        if (this.stateTime > this.stateLength) this.set('idle', 0.25);
        break;
      case 'move': {
        const arrived = this.approach(this.goal, d.speed * 1.4, t);
        if (arrived || this.stateTime > this.stateLength) this.set('idle', sim.rng.range(0.15, 0.5));
        break;
      }
      case 'reload':
        this.exposure = damp(this.exposure, this.socket.cover ? 0.15 : 1, 10, dt);
        if (this.stateTime > this.stateLength) { this.attacks = 0; this.set('idle', 0.2); }
        break;
      case 'stunned':
        this.exposure = damp(this.exposure, 1, 8, dt);
        if (this.stateTime > this.stateLength) this.set('idle', 0.3);
        break;
      case 'flee':
        this.approach(this.goal, d.speed * 2, t);
        if (this.stateTime > this.stateLength) { this.removed = true; sim.fled(this); }
        break;
    }
    if (d.hover && this.state !== 'rush' && this.state !== 'strike') this.pos.y += Math.sin(sim.clock * 2.4 + this.uid) * 0.25 * dt;
    this.refreshZones();
  }

  private approach(to: Vector3, speed: number, dt: number): boolean {
    const dx = to.x - this.pos.x, dy = to.y - this.pos.y, dz = to.z - this.pos.z;
    const len = Math.hypot(dx, dy, dz), step = speed * dt;
    if (len <= step || len < 0.02) { this.pos.copy(to); return true; }
    this.pos.x += (dx / len) * step; this.pos.y += (dy / len) * step; this.pos.z += (dz / len) * step;
    return false;
  }

  /** Utility AI: score every action against the situation and take the best. */
  private decide(sim: GameSim, justAttacked = false): void {
    const w = WEIGHTS[this.def.archetype], r = sim.rng;
    const hurt = 1 - clamp01(this.hp / this.def.hp);
    const noise = () => r.range(0.7, 1.3);
    const free = sim.attackers < sim.maxAttackers;
    const attack = (free ? w.attack : 0) * (justAttacked ? 0.55 : 1.25) * noise();
    const cover = this.socket.cover ? w.cover * (0.6 + hurt + Math.min(1, this.exposedFor / 3)) * noise() : 0;
    const move = w.move * (justAttacked ? 1.2 : 0.7) * noise();
    const reload = this.attacks >= 3 && this.def.attack === 'gun' ? 1.4 : 0;
    const best = Math.max(attack, cover, move, reload, w.idle * noise());
    if (best === attack && attack > 0) this.beginAttack(sim);
    else if (best === cover) this.set('cover', r.range(0.9, 2.1));
    else if (best === reload) this.set('reload', 1.6);
    else if (best === move) this.relocate(sim);
    else this.set('idle', r.range(0.4, 0.9));
  }

  private beginAttack(sim: GameSim): void {
    this.token = true;
    sim.attackers++;
    const a = this.def.attack;
    if (a === 'melee' || a === 'steal' || a === 'explode' || (this.disarmed && !this.def.hover)) { this.set('rush'); sim.emit({ type: 'enemy_rush', enemy: this }); return; }
    if (a === 'summon' && (this.summoned >= 2 || !this.def.minion)) { this.release(sim); this.relocate(sim); return; }
    if (a === 'summon') this.summoned++;
    this.set('aim', sim.telegraph(TELEGRAPH[this.def.archetype]));
    sim.emit({ type: 'enemy_aim', enemy: this });
  }

  private relocate(sim: GameSim): void {
    const r = sim.rng, a = this.socket.at;
    const x = Math.max(-6.5, Math.min(6.5, a[0] + r.range(-2.6, 2.6)));
    const z = Math.max(6, a[2] + r.range(-2.2, 2.2));
    const y = this.def.hover ? Math.max(0.6, this.home.y - this.frame.pos.y + r.range(-0.7, 0.7)) : a[1];
    RailPath.place(this.frame, a[1] > 2 ? a[0] + r.range(-0.8, 0.8) : x, y, a[1] > 2 ? a[2] : z, this.goal);
    if (this.def.archetype === 'teleporter') {
      sim.emit({ type: 'teleport', at: this.pos.clone(), to: this.goal.clone() });
      this.pos.copy(this.goal);
      this.opacity = 0;
      this.set('idle', r.range(0.35, 0.8));
    } else this.set('move', 3);
  }

  /** Apply damage. Returns true when this hit defeats the enemy. */
  damage(amount: number, zone: ZoneName, sim: GameSim): boolean {
    this.hp -= amount;
    this.flash = 1;
    if (this.hp <= 0) return true;
    if (zone === 'weapon' && !this.disarmed) { this.disarmed = true; this.interrupt(sim, 1.6); }
    else if (zone === 'leg') { this.slow = 2.2; }
    else if (zone === 'arm' && this.state === 'aim') this.stateTime = Math.max(0, this.stateTime - 0.45);
    else if (amount > this.def.hp * 0.3 && this.def.archetype !== 'tank') this.interrupt(sim, 0.35);
    return false;
  }

  interrupt(sim: GameSim, seconds: number): void {
    if (!this.alive || this.state === 'enter') return;
    this.release(sim);
    this.set('stunned', seconds);
  }

  kill(sim: GameSim): void { this.release(sim); this.set('defeated', 1.6); this.exposure = 1; }

  private refreshZones(): void {
    const s = Math.sin(this.yaw), c = Math.cos(this.yaw);
    const duck = (1 - this.exposure) * this.height * 0.5;
    for (let i = 0; i < this.zones.length; i++) {
      const l = this.local[i]!, z = this.zones[i]!;
      z.ax = this.pos.x + l.ax * c + l.az * s; z.az = this.pos.z - l.ax * s + l.az * c; z.ay = this.pos.y + l.ay - duck;
      z.bx = this.pos.x + l.bx * c + l.bz * s; z.bz = this.pos.z - l.bx * s + l.bz * c; z.by = this.pos.y + l.by - duck;
      if (l.name === 'weapon') z.r = this.disarmed ? 0 : l.r;
    }
  }
}
