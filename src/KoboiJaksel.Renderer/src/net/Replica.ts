import { Vector3 } from 'three';
import { GameSim } from '../combat/GameSim';
import type { Civilian, Pickup, Projectile, Prop, SimEvent } from '../combat/SimEvents';
import type { MissionConfig } from '../contracts';
import { Boss, type BossState } from '../enemies/Boss';
import { Enemy, type EnemyState } from '../enemies/Enemy';
import { damp, lerp, wrapAngle } from '../engine/math';

const STATES: EnemyState[] = ['enter', 'idle', 'aim', 'attack', 'rush', 'strike', 'cover', 'move', 'reload', 'stunned', 'flee', 'defeated'];
const BOSS_STATES: BossState[] = ['intro', 'idle', 'windup', 'attack', 'open', 'shift', 'finisher', 'defeated'];
const r2 = (v: number) => Math.round(v * 100) / 100;
type V3 = [number, number, number];
const pack = (v: Vector3): V3 => [r2(v.x), r2(v.y), r2(v.z)];

/** What the host sends about 15 times a second. Arrays keep it small: roughly 1-3 KB for a busy fight. */
export interface Snapshot {
  t: number; rail: [time: number, locked: 0 | 1, crouch: number, sway: number]; path: string; s: string; c: number; ts: number;
  hp: number; cov: number; inc: 0 | 1; fear: number; prog: number;
  e: [uid: number, type: string, socket: string, x: number, y: number, z: number, yaw: number, state: number, stateTime: number, telegraph: number, exposure: number, opacity: number, hp: number, flags: number][];
  b: [id: string, x: number, y: number, z: number, state: number, stateTime: number, phase: number, hp: number, telegraph: number, attack: string, marks: number, frame: V3] | null;
  o: [uid: number, type: string, x: number, y: number, z: number, yaw: number][];
  v: [uid: number, type: string, x: number, y: number, z: number, yaw: number, state: string, time: number][];
  k: [uid: number, type: string, x: number, y: number, z: number, life: number, id: string][];
  q: [uid: number, kind: string, from: V3, to: V3, t: number, dur: number, arc: number, r: number][];
  p: [x: number, y: number, slot: number, ammo: number, reload: number, special: number, left: number][];
  ch: [id: string, label: string, rail: string, at: V3][] | null;
  ev: SimEvent[];
}

/** Collects what happened since the last snapshot and serialises the public state of the host's simulation. */
export class SnapshotWriter {
  private events: SimEvent[] = [];
  constructor(private readonly sim: GameSim) {
    // Entities travel in the snapshot itself; events that point at them are replayed from the state change instead.
    sim.on((e) => { if (!('enemy' in e) && !('boss' in e) && e.type !== 'projectile' && e.type !== 'civilian') this.events.push(e); else if ('enemy' in e) this.events.push({ ...e, enemy: { uid: e.enemy.uid } } as unknown as SimEvent); else if ('boss' in e) this.events.push({ ...e, boss: null } as unknown as SimEvent); });
  }
  take(): Snapshot {
    const s = this.sim, b = s.boss, ev = this.events;
    this.events = [];
    const path = Object.entries(s.rails).find(([, p]) => p === s.rail.path)?.[0] ?? s.config.level.railPath;
    return {
      t: r2(s.clock), rail: [r2(s.rail.time), s.rail.locked ? 1 : 0, r2(s.rail.crouch), r2(s.rail.sway)], path, s: s.state, c: r2(s.clock), ts: r2(s.timeScale),
      hp: r2(s.health), cov: Math.round(s.coverHealth), inc: s.inCover ? 1 : 0, fear: r2(s.fear), prog: r2(s.director.progress),
      e: s.enemies.map((e) => [e.uid, e.def.id, e.socket.id, r2(e.pos.x), r2(e.pos.y), r2(e.pos.z), r2(e.yaw), STATES.indexOf(e.state), r2(e.stateTime), r2(e.telegraph), r2(e.exposure), r2(e.opacity), r2(e.hp), (e.burn > 0 ? 1 : 0) | (e.frozen > 0 ? 2 : 0) | (e.disarmed ? 4 : 0)]),
      b: b ? [b.def.id, r2(b.pos.x), r2(b.pos.y), r2(b.pos.z), BOSS_STATES.indexOf(b.state), r2(b.stateTime), b.phase, r2(b.hp), r2(b.telegraph), b.attack ?? '', b.marks.reduce((n, m, i) => n | (m ? 1 << i : 0), 0), pack(b.frame.pos)] : null,
      o: s.props.filter((o) => !o.broken).map((o) => [o.uid, o.type, r2(o.pos.x), r2(o.pos.y), r2(o.pos.z), r2(o.yaw)]),
      v: s.civilians.map((c) => [c.uid, c.type, r2(c.pos.x), r2(c.pos.y), r2(c.pos.z), r2(c.yaw), c.state, r2(c.time)]),
      k: s.pickups.map((k) => [k.uid, k.type, r2(k.pos.x), r2(k.pos.y), r2(k.pos.z), r2(k.life), k.id ?? '']),
      q: s.projectiles.map((q) => [q.uid, q.kind, pack(q.from), pack(q.to), r2(q.t), r2(q.duration), r2(q.arc), r2(q.r)]),
      p: s.players.map((p) => [r2(p.input.x), r2(p.input.y), p.slot, p.weapon.ammo, r2(p.weapon.reloading), Math.round(p.special), r2(p.specialLeft)]),
      ch: s.director.choice?.map((o) => [o.id, o.label, o.rail, pack(o.pos)] as [string, string, string, V3]) ?? null,
      ev,
    };
  }
}

/**
 * Guest side of online co-op. It has the same public shape as GameSim, so rendering, audio and the HUD work
 * unchanged, but every value comes from the host's snapshots and is smoothed between them. Only the local player's
 * aim is immediate.
 */
export class ReplicaSim extends GameSim {
  localIndex = 0;
  private snap: Snapshot | null = null;
  private readonly targets = new Map<number, { p: Vector3; yaw: number }>();
  private railTarget = 0;
  private bossTarget = new Vector3();
  private progressValue = 0;

  constructor(config: MissionConfig) { super(config); }
  override start(): void { this.emit({ type: 'music', mood: 'explore' }); this.game('level_start', 0, { id: this.config.level.id }); }
  override tryDodge(): void { this.wantDodge = true; }
  wantDodge = false;

  apply(s: Snapshot): void {
    this.snap = s;
    this.railTarget = s.rail[0]; this.rail.locked = s.rail[1] === 1;
    const path = this.rails[s.path];
    if (path && path !== this.rail.path) this.rail.branchTo(path);
    this.clock = s.c; this.timeScale = s.ts; this.state = s.s as GameSim['state'];
    this.health = s.hp; this.coverHealth = s.cov; this.inCover = s.inc === 1; this.fear = s.fear; this.progressValue = s.prog;
    this.syncEnemies(s); this.syncBoss(s);
    sync(this.props, s.o, (d): Prop => ({ uid: d[0], type: d[1] as Prop['type'], pos: new Vector3(d[2], d[3], d[4]), yaw: d[5], r: 0.5, hp: 1, broken: false }), () => {});
    sync(this.civilians, s.v, (d): Civilian => ({ uid: d[0], type: d[1], pos: new Vector3(d[2], d[3], d[4]), yaw: d[5], state: d[6] as Civilian['state'], time: d[7] }), (c, d) => { c.state = d[6] as Civilian['state']; c.time = d[7]; });
    sync(this.pickups, s.k, (d): Pickup => ({ uid: d[0], type: d[1] as Pickup['type'], pos: new Vector3(d[2], d[3], d[4]), life: d[5], ...(d[6] ? { id: d[6] } : {}) }), (k, d) => { k.life = d[5]; });
    sync(this.projectiles, s.q, (d): Projectile => ({ uid: d[0], kind: d[1], from: new Vector3(...d[2]), to: new Vector3(...d[3]), pos: new Vector3(...d[2]), t: d[4], duration: d[5], arc: d[6], damage: 0, r: d[7], dead: false, owner: 0 }), (q, d) => { q.t = Math.max(q.t, d[4]); });
    s.p.forEach((d, i) => {
      const p = this.players[i];
      if (!p) return;
      if (i !== this.localIndex) { p.input.x = lerp(p.input.x, d[0], 0.7); p.input.y = lerp(p.input.y, d[1], 0.7); }
      p.slot = d[2]; p.weapon.ammo = d[3]; p.weapon.reloading = d[4]; p.special = d[5]; p.specialLeft = d[6];
    });
    this.director.choice = s.ch?.map(([id, label, rail, at]) => ({ id, label, rail, pos: new Vector3(...at) })) ?? null;
    for (const e of s.ev) this.replay(e);
  }

  private replay(raw: SimEvent): void {
    const e = { ...raw } as Record<string, unknown> & { type: string };
    if ('enemy' in e) { const enemy = this.enemies.find((x) => x.uid === (e['enemy'] as { uid: number }).uid); if (!enemy) return; e['enemy'] = enemy; }
    if ('boss' in e) { if (!this.boss) return; e['boss'] = this.boss; }
    for (const [k, v] of Object.entries(e)) if (v && typeof v === 'object' && 'x' in v && 'z' in v && !(v instanceof Vector3) && !(v instanceof Enemy)) { const p = v as { x: number; y: number; z: number }; e[k] = new Vector3(p.x, p.y, p.z); }
    this.emit(e as unknown as SimEvent);
  }

  private syncEnemies(s: Snapshot): void {
    const live = new Set<number>();
    for (const d of s.e) {
      live.add(d[0]);
      let e = this.enemies.find((x) => x.uid === d[0]);
      if (!e) {
        const def = this.config.enemies[d[1]], socket = this.config.spawns[d[2]];
        if (!def || !socket) continue;
        e = new Enemy(d[0], def, socket, this.rail.frame(), 1, 1);
        e.pos.set(d[3], d[4], d[5]);
        this.enemies.push(e);
      }
      let t = this.targets.get(d[0]);
      if (!t) this.targets.set(d[0], (t = { p: new Vector3(), yaw: 0 }));
      t.p.set(d[3], d[4], d[5]); t.yaw = d[6];
      if (d[12] < e.hp - 0.5) e.flash = 1;
      e.state = STATES[d[7]]!; e.stateTime = d[8]; e.telegraph = d[9]; e.exposure = d[10]; e.opacity = d[11]; e.hp = d[12];
      e.burn = d[13] & 1 ? 1 : 0; e.frozen = d[13] & 2 ? 1 : 0; e.disarmed = !!(d[13] & 4);
    }
    for (let i = this.enemies.length - 1; i >= 0; i--) if (!live.has(this.enemies[i]!.uid)) { this.enemies[i]!.removed = true; this.targets.delete(this.enemies[i]!.uid); this.enemies.splice(i, 1); }
  }

  private syncBoss(s: Snapshot): void {
    if (!s.b) return;
    const [id, x, y, z, state, stateTime, phase, hp, telegraph, attack, marks] = s.b, def = this.config.bosses[id];
    if (!def) return;
    if (!this.boss || this.boss.def.id !== id) { this.boss = new Boss(def, this.rail.path.frame(s.rail[0] / this.rail.path.duration), this.difficulty.enemyHealth); this.boss.pos.set(x, y, z); }
    const b = this.boss;
    this.bossTarget.set(x, y, z);
    if (hp < b.hp - 0.5) b.flash = 0.6;
    b.mirror(BOSS_STATES[state]!, stateTime, phase, hp, telegraph, attack as NonNullable<Boss['attack']> | '', b.phaseDef.weakPoints.map((_, i) => !!(marks & (1 << i))));
  }

  override update(realDt: number): void {
    const dt = Math.min(realDt, 0.05), wdt = dt * this.timeScale;
    this.rail.crouch = damp(this.rail.crouch, this.snap?.rail[2] ?? 0, 13, dt);
    this.rail.sway = damp(this.rail.sway, this.snap?.rail[3] ?? 0, 10, dt);
    // Nudge the local rail towards the host's clock instead of jumping to it.
    this.rail.update(dt);
    const gap = this.railTarget - this.rail.time;
    if (Math.abs(gap) > 0.02) this.rail.time += gap * (Math.abs(gap) > 1.5 ? 1 : 1 - Math.exp(-4 * dt));
    if (this.boss?.alive) this.rail.lookAt(new Vector3(this.boss.pos.x, this.boss.pos.y + this.boss.def.height * 0.45, this.boss.pos.z)); else this.rail.lookAt(null);
    for (const e of this.enemies) {
      const t = this.targets.get(e.uid);
      if (t) { e.pos.lerp(t.p, 1 - Math.exp(-13 * dt)); e.yaw += wrapAngle(t.yaw - e.yaw) * (1 - Math.exp(-10 * dt)); }
      e.stateTime += wdt; e.flash = Math.max(0, e.flash - dt * 6);
    }
    if (this.boss) { this.boss.pos.lerp(this.bossTarget, 1 - Math.exp(-10 * dt)); this.boss.follow(wdt); }
    for (const q of this.projectiles) { q.t += wdt / q.duration; const k = Math.min(1, q.t); q.pos.lerpVectors(q.from, q.to, k); q.pos.y += Math.sin(k * Math.PI) * q.arc; }
    for (const c of this.civilians) c.time += wdt;
  }
  override vitals() { return { ...super.vitals(), progress: this.progressValue }; }
}

function sync<T extends { uid: number }, D extends [number, ...unknown[]]>(list: T[], data: D[], make: (d: D) => T, patch: (x: T, d: D) => void): void {
  const ids = new Set(data.map((d) => d[0]));
  for (let i = list.length - 1; i >= 0; i--) if (!ids.has(list[i]!.uid)) list.splice(i, 1);
  for (const d of data) { const x = list.find((o) => o.uid === d[0]); if (x) patch(x, d); else list.push(make(d)); }
}
