import { Ray, Vector3 } from 'three';
import { RailCamera } from '../camera/RailCamera';
import { RailPath } from '../camera/RailPath';
import type { DifficultySettings, Element, GameEvent, MissionConfig, SpawnEntry, Vitals } from '../contracts';
import { Rng } from '../engine/Rng';
import { clamp01, damp } from '../engine/math';
import { Boss } from '../enemies/Boss';
import { Enemy } from '../enemies/Enemy';
import { Director } from './Director';
import { pickZone, raySphere, type Zone, type ZoneName } from './HitTest';
import type { Civilian, Pickup, Projectile, Prop, PropType, SimEvent } from './SimEvents';
import { WeaponState, affinity } from './Weapons';

const PROP: Record<PropType, { r: number; hp: number }> = {
  gas_melon: { r: 0.42, hp: 1 }, gerobak_bakso: { r: 0.95, hp: 60 }, telolet_bus: { r: 0.7, hp: 1 },
  crate: { r: 0.55, hp: 30 }, glass: { r: 0.8, hp: 1 }, atm: { r: 0.7, hp: 70 }, lamp: { r: 0.4, hp: 1 },
};
const SPECIAL_SECONDS = { jaksel_mode: 5, cabe_rawit_barrage: 2.6, jurus_anti_rusuh: 0.6, tujuh_penjuru: 1.2 } as const;
const COVER_MAX = 100;
const DODGE_TIME = 0.5, DODGE_COOLDOWN = 1.1;

export interface PlayerInput { x: number; y: number; fire: boolean; pressed: boolean; reload: boolean; special: boolean; cycle: number; }
export const idleInput = (): PlayerInput => ({ x: 0, y: 0, fire: false, pressed: false, reload: false, special: false, cycle: 0 });

export class PlayerSim {
  readonly weapons: WeaponState[];
  slot = 0;
  special = 0;
  specialLeft = 0;
  private barrage = 0;
  readonly input = idleInput();
  readonly ray = new Ray();
  constructor(readonly index: number, readonly config: MissionConfig['players'][number]) { this.weapons = config.weapons.map((w) => new WeaponState(w)); }
  get weapon(): WeaponState { return this.weapons[this.slot]!; }
  tickBarrage(dt: number, every: number): number { this.barrage += dt; let n = 0; while (this.barrage >= every) { this.barrage -= every; n++; } return n; }
}

/**
 * The whole frame-by-frame game, without GPU, DOM or audio. The view reads its public state and listens to `on`;
 * tests drive it directly, which is how every level is proven completable.
 */
export class GameSim {
  readonly rail: RailCamera;
  readonly rails: Record<string, RailPath> = {};
  readonly rng: Rng;
  readonly players: PlayerSim[];
  readonly director: Director;
  readonly enemies: Enemy[] = [];
  readonly projectiles: Projectile[] = [];
  readonly props: Prop[] = [];
  readonly civilians: Civilian[] = [];
  readonly pickups: Pickup[] = [];
  boss: Boss | null = null;
  state: 'intro' | 'run' | 'down' | 'complete' = 'intro';
  clock = 0;
  health: number;
  readonly maxHealth: number;
  coverHealth = COVER_MAX;
  inCover = false;
  wantCover = false;
  dodge = 0;
  dodgeCooldown = 0;
  fear = 0;
  attackers = 0;
  maxAttackers: number;
  timeScale = 1;
  difficulty: DifficultySettings;
  private coverLock = 0;
  private dodgeSide = 1;
  private uid = 1;
  private readonly sink: ((e: SimEvent) => void)[] = [];
  private readonly mut: Set<string>;
  private readonly v = new Vector3();

  constructor(readonly config: MissionConfig) {
    this.rng = new Rng(config.seed);
    this.mut = new Set(config.mutators);
    for (const [id, def] of Object.entries(config.rails)) this.rails[id] = new RailPath(def);
    this.rail = new RailCamera(this.rails[config.level.railPath]!);
    if (config.startTime) this.rail.time = config.startTime;
    this.players = config.players.map((p, i) => new PlayerSim(i, p));
    this.maxHealth = this.health = this.has('one_hit') ? 1 : Math.max(...config.players.map((p) => p.maxHealth));
    this.difficulty = config.difficulty;
    this.maxAttackers = config.difficulty.attackers;
    this.director = new Director(this);
  }

  has(mutator: string): boolean { return this.mut.has(mutator); }
  on(fn: (e: SimEvent) => void): void { this.sink.push(fn); }
  emit(e: SimEvent): void { for (const f of this.sink) f(e); }
  game(type: string, player = 0, data: Partial<GameEvent> = {}): void { this.emit({ type: 'game', event: { type, player, ...data } }); }
  nextId(): number { return this.uid++; }
  /** Telegraph length after difficulty and mutators. */
  telegraph(seconds: number): number { return seconds * this.difficulty.telegraph * (this.has('fast_enemies') ? 0.65 : 1); }
  get perk() { return this.config.players[0]!; }

  start(): void { this.emit({ type: 'music', mood: 'explore' }); this.game('level_start', 0, { id: this.config.level.id }); }

  // ---------------------------------------------------------------- update
  update(realDt: number): void {
    const dt = Math.min(realDt, 0.05);
    if (this.state === 'complete') { this.rail.update(dt); return; }
    if (this.state === 'down') return;
    const bullet = this.players.some((p) => p.specialLeft > 0 && p.config.special === 'jaksel_mode');
    const slow = bullet ? 0.32 : this.boss?.state === 'finisher' ? 0.55 : 1;
    this.timeScale = damp(this.timeScale, slow, 9, dt);
    const wdt = dt * this.timeScale;
    this.clock += wdt;

    this.updateDefence(dt);
    this.rail.update(dt);
    this.director.update(wdt);
    for (const p of this.players) this.updatePlayer(p, dt);
    for (const e of this.enemies) e.update(wdt, this);
    this.boss?.update(wdt, this);
    this.updateProjectiles(wdt);
    this.updateMisc(wdt);
    this.updateFear(dt);
    prune(this.enemies, (e) => e.removed);
    prune(this.projectiles, (p) => p.dead);
    prune(this.pickups, (p) => p.life <= 0);
  }

  private updateDefence(dt: number): void {
    this.coverLock = Math.max(0, this.coverLock - dt);
    const was = this.inCover;
    this.inCover = this.wantCover && this.coverLock <= 0;
    this.rail.crouch = damp(this.rail.crouch, this.inCover ? 1 : 0, 13, dt);
    if (this.inCover && !was) for (const p of this.players) this.reload(p, 0.7);
    if (!this.inCover) this.coverHealth = Math.min(COVER_MAX, this.coverHealth + dt * 3);
    this.dodgeCooldown = Math.max(0, this.dodgeCooldown - dt);
    this.dodge = Math.max(0, this.dodge - dt);
    this.rail.sway = damp(this.rail.sway, this.dodge > 0 ? this.dodgeSide * 1.25 : 0, 9, dt);
  }

  tryDodge(): void {
    if (this.dodgeCooldown > 0 || this.state !== 'run') return;
    this.dodge = DODGE_TIME; this.dodgeCooldown = DODGE_COOLDOWN; this.dodgeSide *= -1;
    this.wantCover = false;
  }

  private updatePlayer(p: PlayerSim, dt: number): void {
    const i = p.input;
    this.rail.ray(i.x, i.y, p.ray);
    for (const w of p.weapons) if (w.update(dt) && w === p.weapon) this.emit({ type: 'reloaded', player: p.index });
    if (p.specialLeft > 0) {
      p.specialLeft -= dt;
      if (p.config.special === 'cabe_rawit_barrage') for (let n = p.tickBarrage(dt, 0.1); n > 0; n--) this.autoShot(p, 26, 'none');
      if (p.config.special === 'tujuh_penjuru') for (let n = p.tickBarrage(dt, 0.17); n > 0; n--) this.autoShot(p, 60, 'spirit');
      if (p.specialLeft <= 0) this.emit({ type: 'special_end', player: p.index });
    }
    if (i.cycle) {
      p.slot = (p.slot + i.cycle + p.weapons.length) % p.weapons.length;
      i.cycle = 0;
      this.emit({ type: 'weapon', player: p.index, weapon: p.weapon.stats.id });
    }
    if (i.reload) { i.reload = false; this.reload(p); }
    if (i.special) { i.special = false; this.useSpecial(p); }
    const wants = i.pressed || (i.fire && p.weapon.stats.automatic);
    i.pressed = false;
    if (!wants || this.state !== 'run' || this.rail.crouch > 0.5) return;
    if (this.has('no_reload')) p.weapon.ammo = p.weapon.stats.magazine;
    if (p.weapon.ready) this.fire(p);
    else if (p.weapon.ammo <= 0 && p.weapon.reloading <= 0) { this.emit({ type: 'empty', player: p.index }); this.reload(p); }
  }

  reload(p: PlayerSim, factor = 1): void {
    const f = factor * (this.fear > 0.95 ? 1.5 : 1);
    if (p.weapon.startReload(f)) this.emit({ type: 'reload', player: p.index, seconds: p.weapon.reloading });
  }

  private useSpecial(p: PlayerSim): void {
    if (p.special < 100 || p.specialLeft > 0) return;
    p.special = 0;
    const kind = p.config.special;
    p.specialLeft = SPECIAL_SECONDS[kind];
    this.emit({ type: 'special', player: p.index, kind, seconds: p.specialLeft });
    this.game('special', p.index, { id: kind });
    if (kind === 'jurus_anti_rusuh') {
      for (const e of this.enemies) { e.interrupt(this, 4); e.slow = 5; }
      for (const s of this.projectiles) this.downProjectile(s, p.index, false);
      this.boss?.stagger(3.5);
      this.coverHealth = COVER_MAX; this.coverLock = 0;
    }
    if (kind === 'tujuh_penjuru') this.fear = 0;
  }

  // ---------------------------------------------------------------- shooting
  private fire(p: PlayerSim): void {
    const w = p.weapon, s = w.stats;
    w.ammo--;
    w.cooldown = 1 / s.fireRate;
    let landed = false;
    const spread = s.spread * (1 + this.fear * 0.8);
    for (let n = 0; n < s.pellets; n++) {
      const ray = p.ray.clone();
      if (spread > 0) {
        ray.direction.x += this.rng.range(-spread, spread); ray.direction.y += this.rng.range(-spread, spread); ray.direction.z += this.rng.range(-spread, spread);
        ray.direction.normalize();
      }
      landed = this.trace(p, ray, s.damage, s.element, s.splash ?? 0, s.chain ?? 0, n === 0) || landed;
    }
    this.game('shot', p.index, { flag: landed, id: s.id });
    if (p.specialLeft > 0 && p.config.special === 'jaksel_mode') for (let n = 0; n < 2; n++) this.autoShot(p, s.damage * s.pellets * 0.7, s.element);
    if (w.ammo <= 0) this.reload(p);
  }

  /** Fire one ray into the world. Returns true when it hit something that matters. */
  private trace(p: PlayerSim, ray: Ray, damage: number, element: Element, splash: number, chain: number, lead: boolean): boolean {
    let best = Infinity, act: (() => boolean) | null = null, surface: 'flesh' | 'world' | 'prop' | 'armor' | 'air' = 'world';
    const at = new Vector3();
    const consider = (t: number, s: typeof surface, fn: () => boolean) => { if (t >= 0 && t < best) { best = t; act = fn; surface = s; } };
    for (const s of this.projectiles) consider(raySphere(ray, s.pos, s.r + 0.12), 'prop', () => { this.downProjectile(s, p.index, true); return true; });
    for (const k of this.pickups) consider(raySphere(ray, k.pos, 0.42), 'prop', () => { this.collect(k, p.index); return true; });
    for (const c of this.civilians) if (c.state === 'panic') consider(raySphere(ray, this.v.copy(c.pos).setY(c.pos.y + 1.05), 0.36), 'flesh', () => { this.hitCivilian(c, p.index); return false; });
    for (const o of this.props) if (!o.broken) consider(raySphere(ray, o.pos, o.r), 'prop', () => { this.damageProp(o, damage, p.index); return true; });
    for (const e of this.enemies) {
      if (!e.hittable) continue;
      const h = pickZone(ray, e.zones, 0.02);
      if (h) consider(h.t, 'flesh', () => { this.hitEnemy(e, h.zone.name, damage, element, p, at); return true; });
    }
    const b = this.boss;
    if (b?.alive) {
      const h = pickZone(ray, b.zones);
      if (h) consider(h.t, h.zone.name === 'weak' ? 'flesh' : 'armor', () => this.hitBoss(b, h.zone, damage, element, p, at));
    }
    // Choosing a branch is done by shooting its sign.
    if (this.director.choice) for (const o of this.director.choice) consider(raySphere(ray, o.pos, 1.3), 'prop', () => { this.director.choose(o.id); return true; });
    const groundT = ray.direction.y < -0.01 ? (this.rail.frame().pos.y - ray.origin.y) / ray.direction.y : Infinity;
    const wall = Math.min(groundT, 60);
    const ground = groundT < 60;
    const t = Math.min(best, wall);
    at.copy(ray.direction).multiplyScalar(t).add(ray.origin);
    const world = best >= wall;
    this.emit({
      type: 'shot', player: p.index, from: ray.origin.clone(), to: at.clone(), weapon: lead ? p.weapon.stats.id : '', element, sound: p.weapon.stats.sound,
      normal: world && ground ? new Vector3(0, 1, 0) : ray.direction.clone().negate(), surface: world ? (ground ? 'world' : 'air') : surface,
    });
    const hit = world || !act ? false : (act as () => boolean)();
    if (splash > 0) return this.explode(at, splash, damage * 0.7, element, p.index) || hit;
    if (chain > 0 && hit) this.chain(at, chain, damage * 0.6, p);
    return hit;
  }

  /** Homing shot used by specials: picks the most dangerous visible target. */
  private autoShot(p: PlayerSim, damage: number, element: Element): void {
    const from = this.rail.camera.position;
    const b = this.boss;
    if (b?.alive && !b.invulnerable) {
      const i = b.state === 'finisher' ? b.marks.indexOf(true) : 0;
      const at = b.weakPosition(Math.max(0, i), new Vector3());
      this.emit({ type: 'shot', player: p.index, from: from.clone(), to: at.clone(), weapon: '', element, sound: '', surface: 'flesh' });
      this.hitBoss(b, b.zones[Math.max(0, i)]!, damage, element, p, at);
      return;
    }
    let best: Enemy | null = null, score = -1;
    for (const e of this.enemies) {
      if (!e.hittable) continue;
      const s = e.telegraph * 2 + 1 / (1 + e.pos.distanceTo(from)) + this.rng.next() * 0.3;
      if (s > score) { score = s; best = e; }
    }
    if (!best) return;
    const z = best.zones[0]!, at = new Vector3(z.ax, z.ay, z.az);
    this.emit({ type: 'shot', player: p.index, from: from.clone(), to: at.clone(), weapon: '', element, sound: '', surface: 'flesh' });
    this.hitEnemy(best, 'head', damage, element, p, at);
  }

  private hitEnemy(e: Enemy, zone: ZoneName, base: number, element: Element, p: PlayerSim, at: Vector3): void {
    if (this.director.duel?.enemy === e && !this.director.duelHit()) return;
    const mult = zone === 'head' ? 2.4 * p.config.headshotBonus : zone === 'arm' || zone === 'leg' ? 0.7 : zone === 'weapon' ? 0.5 : 1;
    if (this.has('headshots_only') && zone !== 'head') { this.emit({ type: 'hit', player: p.index, at, zone, amount: 0, crit: false, element, weak: false }); return; }
    const crit = this.rng.chance(p.weapon.stats.crit);
    const amount = base * mult * affinity(element, e.def.kind) * (e.def.kind === 'spirit' ? p.config.spiritBonus : 1) * (crit ? 1.8 : 1);
    const armed = !e.disarmed;
    this.emit({ type: 'hit', player: p.index, at: at.clone(), zone, amount, crit, element, weak: false });
    this.game('hit', p.index, { id: e.def.id, zone, value: Math.round(amount), flag: crit });
    this.status(e, element);
    this.gainSpecial(p, zone === 'head' ? 3.2 : 1.4);
    if (e.damage(amount, zone, this)) this.defeat(e, zone, p.index, element);
    else if (zone === 'weapon' && armed && e.disarmed) { this.emit({ type: 'disarm', enemy: e }); this.game('disarm', p.index, { id: e.def.id }); }
  }

  private status(e: Enemy, element: Element): void {
    if (element === 'fire' || element === 'spicy') e.burn = Math.max(e.burn, 2.5);
    if (element === 'cryo') { e.frozen = e.def.archetype === 'tank' ? 0.8 : 1.8; e.slow = 4; }
    if (element === 'shock') e.interrupt(this, 0.5);
  }

  private hitBoss(b: Boss, zone: Zone, base: number, element: Element, p: PlayerSim, at: Vector3): boolean {
    const weak = zone.name === 'weak';
    const crit = weak && this.rng.chance(p.weapon.stats.crit);
    const raw = base * affinity(element, b.def.kind) * (weak ? p.config.headshotBonus : 1) * (b.def.kind === 'spirit' ? p.config.spiritBonus : 1) * (crit ? 1.8 : 1);
    const dealt = b.damage(raw, zone, this);
    this.emit({ type: 'hit', player: p.index, at: at.clone(), zone: zone.name, amount: dealt, crit, element, weak });
    if (dealt > 0) { this.game('boss_hit', p.index, { id: b.def.id, zone: zone.name, value: Math.round(dealt), flag: crit }); this.gainSpecial(p, weak ? 1.6 : 0.3); }
    return dealt > 0;
  }

  defeat(e: Enemy, zone: ZoneName, player: number, element: Element = 'none'): void {
    if (!e.alive) return;
    e.kill(this);
    this.fear = Math.max(0, this.fear - 0.08);
    this.emit({ type: 'enemy_down', enemy: e, zone, element });
    this.game('defeat', player, { id: e.def.id, zone, value: e.def.score, extra: Math.round(e.pos.distanceTo(this.rail.camera.position)), flag: e.stolen > 0 });
    if (this.has('explosive_enemies')) this.explode(e.pos.clone().setY(e.pos.y + 0.8), 2.4, 40, 'blast', player);
    if (this.rng.chance(0.09)) this.addPickup(this.health < this.maxHealth * 0.55 ? 'coffee' : this.rng.chance(0.5) ? 'coin' : 'ice_tea', e.pos.clone().setY(e.pos.y + 1.2));
  }

  bossDefeated(b: Boss, perfect: boolean): void {
    for (const e of this.enemies) if (e.alive) { e.kill(this); this.emit({ type: 'enemy_down', enemy: e, zone: 'body', element: 'none' }); }
    for (const s of this.projectiles) this.downProjectile(s, 0, false);
    this.emit({ type: 'boss_down', boss: b, perfect });
    this.game('boss_down', 0, { id: b.def.id, value: b.def.score, flag: perfect });
  }

  explode(at: Vector3, radius: number, damage: number, element: Element, player: number): boolean {
    this.emit({ type: 'explosion', at: at.clone(), radius, element });
    let any = false;
    const p = this.players[Math.min(player, this.players.length - 1)]!;
    for (const e of [...this.enemies]) {
      if (!e.hittable) continue;
      const c = this.v.copy(e.pos).setY(e.pos.y + e.height * 0.5), d = c.distanceTo(at);
      if (d < radius + 0.5) { any = true; this.hitEnemy(e, 'body', damage * (1 - 0.6 * clamp01(d / radius)), element, p, c.clone()); }
    }
    for (const o of this.props) if (!o.broken && o.pos.distanceTo(at) < radius) this.damageProp(o, damage, player);
    const b = this.boss;
    if (b?.alive && this.v.copy(b.pos).setY(b.pos.y + b.def.height * 0.5).distanceTo(at) < radius + b.def.height * 0.45) any = this.hitBoss(b, b.zones[0]!, damage * 0.8, element, p, at.clone()) || any;
    return any;
  }

  private chain(at: Vector3, count: number, damage: number, p: PlayerSim): void {
    let from = at.clone();
    const done = new Set<Enemy>();
    for (let n = 0; n < count; n++) {
      let next: Enemy | null = null, best = 6.5;
      for (const e of this.enemies) {
        if (!e.hittable || done.has(e)) continue;
        const d = e.pos.distanceTo(from);
        if (d < best && d > 0.4) { best = d; next = e; }
      }
      if (!next) return;
      done.add(next);
      const to = next.pos.clone().setY(next.pos.y + next.height * 0.65);
      this.emit({ type: 'chain', from, to });
      this.hitEnemy(next, 'body', damage, 'shock', p, to);
      from = to;
    }
  }

  private gainSpecial(p: PlayerSim, amount: number): void { if (p.specialLeft <= 0) p.special = Math.min(100, p.special + amount); }

  // ---------------------------------------------------------------- threats
  enemyAttack(e: Enemy): void {
    const a = e.def.attack;
    const head = new Vector3(e.pos.x, e.pos.y + e.height * 0.65, e.pos.z);
    if (a === 'summon') { for (let i = 0; i < 2; i++) this.spawn(e.def.minion!, this.rng.pick(['left_near', 'right_near', 'left_far', 'right_far'])); this.emit({ type: 'enemy_fire', enemy: e, at: head, hit: false }); return; }
    if (a === 'throw') { this.throwAt(head, e.def.projectile ?? 'bottle', e.def.damage, e.uid, 1.5, 1.1); return; }
    if (a === 'curse') { this.addFear(0.16); this.emit({ type: 'enemy_fire', enemy: e, at: head, hit: true }); this.hurt(e.def.damage * 0.6, 'cover'); return; }
    const hit = this.rng.chance(this.difficulty.enemyAccuracy);
    this.emit({ type: 'enemy_fire', enemy: e, at: head, hit });
    if (hit) this.hurt(e.def.damage, 'dodge');
  }

  enemyStrike(e: Enemy): void {
    const a = e.def.attack;
    if (a === 'explode') { this.explode(e.pos.clone().setY(e.pos.y + 1), 2.6, 60, 'blast', 0); if (e.alive) this.defeat(e, 'body', 0); this.hurt(e.def.damage, 'dodge'); return; }
    const hit = this.dodge <= 0;
    this.emit({ type: 'enemy_strike', enemy: e, hit });
    if (a === 'steal') { if (hit) { e.stolen = 50; this.game('steal', 0, { id: e.def.id, value: 50 }); } return; }
    this.hurt(e.def.damage, 'dodge');
  }

  fled(e: Enemy): void { this.game('fled', 0, { id: e.def.id, value: e.stolen }); }

  private throwAt(from: Vector3, kind: string, damage: number, owner: number, duration: number, arc: number): void {
    const to = this.rail.camera.position.clone().addScaledVector(this.rail.frame().fwd, 0.35);
    const n = this.has('bullet_hell') ? 2 : 1;
    for (let i = 0; i < n; i++) {
      const s: Projectile = { uid: this.nextId(), kind, from: from.clone(), to: to.clone(), pos: from.clone(), t: 0, duration: this.telegraph(duration) + i * 0.3, arc: arc * (this.has('low_gravity') ? 2.2 : 1), damage, r: 0.26, dead: false, owner };
      this.projectiles.push(s);
      this.emit({ type: 'projectile', projectile: s });
    }
  }

  bossProjectile(b: Boss, offset: number, damage: number, high = false): void {
    const f = b.frame;
    const from = b.pos.clone().addScaledVector(f.right, offset * (high ? 2.6 : 1)).setY(b.pos.y + b.def.height * (high ? 1.15 : 0.7));
    this.throwAt(from, b.phaseDef.projectile ?? 'glitch', damage, -1, high ? 2.3 : 1.9, high ? 2.5 : 0.8);
    this.projectiles[this.projectiles.length - 1]!.r = 0.36;
  }

  bossSummon(b: Boss): void {
    const pool = b.phaseDef.minions ?? [];
    if (pool.length && this.enemies.filter((e) => e.alive).length < 6) this.spawn(this.rng.pick(pool), this.rng.pick(['left_near', 'right_near', 'left_far', 'right_far', 'center_far']));
  }

  private updateProjectiles(dt: number): void {
    for (const s of this.projectiles) {
      s.t += dt / s.duration;
      const t = Math.min(1, s.t);
      s.pos.lerpVectors(s.from, s.to, t);
      s.pos.y += Math.sin(t * Math.PI) * s.arc;
      if (s.t >= 1) { s.dead = true; this.hurt(s.damage, 'dodge'); }
    }
  }

  private downProjectile(s: Projectile, player: number, score: boolean): void {
    if (s.dead) return;
    s.dead = true;
    this.emit({ type: 'projectile_down', projectile: s });
    if (score) this.game('intercept', player, { id: s.kind });
  }

  /** Try to hurt the player. Cover blocks everything; `dodge` attacks can also be sidestepped. */
  hurt(amount: number, counter: 'dodge' | 'cover'): void {
    if (this.state !== 'run') return;
    if (counter === 'dodge' && this.dodge > 0) { this.emit({ type: 'dodged' }); this.game('dodge'); return; }
    if (this.rail.crouch > 0.55) {
      this.coverHealth -= (amount * 1.5) / this.perk.coverBonus;
      this.emit({ type: 'blocked' });
      if (this.coverHealth <= 0) { this.coverHealth = COVER_MAX * 0.6; this.coverLock = 3.5; this.wantCover = false; this.emit({ type: 'cover_broken' }); this.game('cover_broken'); }
      return;
    }
    const dealt = Math.max(1, amount * this.difficulty.enemyDamage);
    this.health = Math.max(0, this.health - dealt);
    this.emit({ type: 'player_hurt', amount: dealt });
    this.game('player_hit', 0, { value: Math.round(dealt) });
    if (this.health <= 0) this.down();
  }

  private down(): void {
    this.state = 'down';
    this.wantCover = false;
    this.emit({ type: 'music', mood: 'defeat' });
    this.emit({ type: 'state', state: 'down' });
    this.game('player_down', 0, { value: Math.round(this.clock) });
  }

  /** Resume after C# has spent a continue. */
  revive(): void {
    if (this.state !== 'down') return;
    this.state = 'run';
    this.health = this.maxHealth;
    this.fear = 0; this.coverHealth = COVER_MAX; this.coverLock = 0;
    for (const s of this.projectiles) s.dead = true;
    for (const e of this.enemies) e.interrupt(this, 2.5);
    for (const p of this.players) p.weapon.ammo = p.weapon.stats.magazine;
    this.emit({ type: 'state', state: 'run' });
    this.emit({ type: 'music', mood: this.boss?.alive ? 'boss' : 'combat' });
  }

  addFear(amount: number): void { if (this.config.level.horror > 0) this.fear = clamp01(this.fear + amount * this.config.level.horror * (1 - this.perk.fearResist)); }

  private updateFear(dt: number): void {
    const horror = this.config.level.horror;
    if (horror <= 0) return;
    let near = 0;
    for (const e of this.enemies) if (e.alive && e.def.kind === 'spirit') near += 1 / (1 + e.pos.distanceTo(this.rail.camera.position) * 0.35);
    this.fear = clamp01(this.fear + (near * 0.05 * horror * (1 - this.perk.fearResist) - (this.inCover ? 0.09 : 0.03)) * dt);
  }

  // ---------------------------------------------------------------- world objects
  spawn(type: string, socketId: string): Enemy | null {
    const def = this.config.enemies[type], socket = this.config.spawns[socketId];
    if (!def || !socket) return null;
    const scale = this.has('big_enemies') ? 1.5 : this.has('tiny_enemies') ? 0.6 : 1;
    const e = new Enemy(this.nextId(), def, socket, this.director.frame, this.difficulty.enemyHealth * (this.has('one_shot') ? 0.01 : 1), scale);
    this.enemies.push(e);
    this.emit({ type: 'spawn', enemy: e });
    return e;
  }

  addProp(entry: SpawnEntry): void {
    const type = entry.type as PropType, spec = PROP[type], socket = this.config.spawns[entry.spawn];
    if (!spec || !socket) return;
    const f = this.director.frame, [x, y, z] = socket.at;
    const pos = RailPath.place(f, x, y + (type === 'telolet_bus' ? 1.5 : type === 'lamp' ? 4.4 : spec.r), z + (type === 'telolet_bus' ? 5 : 1.4));
    this.props.push({ uid: this.nextId(), type, pos, yaw: f.yaw, r: spec.r, hp: spec.hp, broken: false });
  }

  private damageProp(o: Prop, damage: number, player: number): void {
    o.hp -= damage;
    if (o.hp > 0 || o.broken) return;
    o.broken = true;
    this.emit({ type: 'prop_broken', prop: o });
    this.game('destroy', player, { id: o.type });
    if (o.type === 'gas_melon') this.explode(o.pos.clone(), 4.6, 110, 'blast', player);
    if (o.type === 'gerobak_bakso') this.emit({ type: 'line', key: 'bakso' });
    if (o.type === 'atm') { this.emit({ type: 'line', key: 'struk' }); for (let i = 0; i < 3; i++) this.addPickup('coin', o.pos.clone().add(new Vector3(this.rng.range(-1, 1), this.rng.range(0.4, 1.4), 0))); }
    if (o.type === 'telolet_bus') { for (const e of this.enemies) e.interrupt(this, 3.2); this.emit({ type: 'telolet', at: o.pos.clone() }); }
  }

  addCivilian(entry: SpawnEntry): void {
    const socket = this.config.spawns[entry.spawn];
    if (!socket) return;
    const [x, y, z] = socket.at;
    const c: Civilian = { uid: this.nextId(), type: entry.type, pos: RailPath.place(this.director.frame, x, y, z), yaw: this.rng.range(-0.6, 0.6), state: 'panic', time: 0 };
    this.civilians.push(c);
    this.emit({ type: 'civilian', civilian: c });
  }

  private hitCivilian(c: Civilian, player: number): void {
    c.state = 'hit'; c.time = 0;
    this.emit({ type: 'civilian', civilian: c });
    this.emit({ type: 'line', key: 'civilian_hit' });
    this.game('civilian_hit', player, { id: c.type });
  }

  rescueAll(): void {
    for (const c of this.civilians) if (c.state === 'panic') { c.state = 'saved'; c.time = 0; this.emit({ type: 'civilian', civilian: c }); this.game('rescue', 0, { id: c.type }); }
  }

  addPickup(type: Pickup['type'], pos: Vector3, id?: string): void { this.pickups.push({ uid: this.nextId(), type, pos, life: type === 'collectible' ? 14 : 8, ...(id ? { id } : {}) }); }

  private collect(k: Pickup, player: number): void {
    k.life = 0;
    if (k.type === 'coffee') this.health = Math.min(this.maxHealth, this.health + 25);
    if (k.type === 'ice_tea') for (const p of this.players) this.gainSpecial(p, 30);
    this.emit({ type: 'pickup', pickup: k });
    this.game('pickup', player, { id: k.id ?? k.type, zone: k.type });
  }

  private updateMisc(dt: number): void {
    for (const c of this.civilians) c.time += dt;
    for (const k of this.pickups) k.life -= dt;
    prune(this.civilians, (c) => c.state !== 'panic' && c.time > 2.5);
  }

  // ---------------------------------------------------------------- snapshot
  vitals(): Vitals {
    const b = this.boss;
    return {
      health: Math.ceil(this.health), maxHealth: this.maxHealth, cover: this.coverLock > 0 ? 0 : Math.round(this.coverHealth), inCover: this.inCover,
      fear: this.fear, progress: this.director.progress, state: this.state, time: this.clock,
      players: this.players.map((p) => ({ ammo: p.weapon.ammo, magazine: p.weapon.stats.magazine, weapon: p.weapon.stats.id, special: Math.round(p.special), reloading: p.weapon.reloading > 0, specialActive: p.specialLeft > 0 })),
      ...(b && b.state !== 'defeated' ? { boss: { id: b.def.id, health: b.hp / b.maxHp, phase: b.phase, phases: b.def.phases.length, open: b.open } } : {}),
    };
  }
}

function prune<T>(list: T[], gone: (v: T) => boolean): void {
  let w = 0;
  for (let i = 0; i < list.length; i++) { const v = list[i]!; if (!gone(v)) list[w++] = v; }
  list.length = w;
}
