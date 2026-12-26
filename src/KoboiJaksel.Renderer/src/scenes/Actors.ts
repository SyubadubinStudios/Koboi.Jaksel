import { Group, Mesh, Quaternion, Vector3 } from 'three';
import type { GameSim } from '../combat/GameSim';
import type { Civilian, Pickup, Projectile, Prop, SimEvent } from '../combat/SimEvents';
import type { MissionConfig } from '../contracts';
import type { GroundDecals } from '../effects/GroundDecals';
import type { Markers } from '../effects/Markers';
import type { Particles } from '../effects/Particles';
import type { Boss } from '../enemies/Boss';
import type { Enemy } from '../enemies/Enemy';
import type { Assets } from '../engine/Assets';
import { clamp01, damp } from '../engine/math';
import type { Materials } from '../shaders/materials';
import { ActorPool, type ActorView } from './ActorView';

interface EnemyView { view: ActorView; state: string; spin: number; }
const CIV_MODEL: Record<string, string> = { tourist: 'civ_tourist', creator: 'civ_creator', vendor: 'civ_vendor', orangutan: 'civ_orangutan' };
const PROP_KIT: Record<Prop['type'], string> = { gas_melon: 'gas_melon', gerobak_bakso: 'gerobak_bakso', telolet_bus: 'bus_tj', crate: 'crate', glass: 'glass', atm: 'vending', lamp: 'lamp' };
const HOPPERS = new Set(['pocong', 'boss_pocong_sultan']);
/** Models without limbs: whole-body motion reads better than an arm animation. */
const HOLO = new Set(['hologram']);
const AXIS = new Vector3(0.4, 1, 0.2).normalize();

/** Turns simulation objects into meshes. Holds no gameplay state: everything is derived from GameSim every frame. */
export class Actors {
  readonly root = new Group();
  readonly pool: ActorPool;
  private readonly enemies = new Map<Enemy, EnemyView>();
  private readonly civilians = new Map<Civilian, ActorView>();
  private readonly items = new Map<number, Group>();
  private readonly itemPool = new Map<string, Group[]>();
  private boss: { sim: Boss; view: ActorView; model: string; state: string; shake: number } | null = null;
  private readonly quat = new Quaternion();
  private readonly v = new Vector3();
  private time = 0;

  constructor(private readonly assets: Assets, private readonly mats: Materials, private readonly sim: GameSim, private readonly particles: Particles, private readonly shadows: boolean) {
    this.pool = new ActorPool(assets, mats, this.root, shadows);
    sim.on((e) => this.onEvent(e));
  }

  /** Load every model this mission can show. */
  async warm(config: MissionConfig): Promise<void> {
    const need = new Map<string, { rig: 'humanoid' | 'quad'; n: number }>();
    const want = (name: string, rig: 'humanoid' | 'quad', n: number) => { const x = need.get(name); need.set(name, { rig, n: Math.max(x?.n ?? 0, n) }); };
    const enemy = (id: string, n: number) => { const d = config.enemies[id]; if (d) { want(d.model, d.rig, n); if (d.minion) enemy(d.minion, Math.max(n, 3)); } };
    for (const e of config.level.encounters) {
      const per = new Map<string, number>();
      for (const x of e.enemies ?? []) per.set(x.type, (per.get(x.type) ?? 0) + 1);
      for (const [id, n] of per) enemy(id, Math.min(n + 1, 5));
      if (e.enemy) enemy(e.enemy, 1);
      for (const c of e.civilians ?? []) want(CIV_MODEL[c.type] ?? 'civ_tourist', 'humanoid', 2);
      const b = config.bosses[e.bossId ?? ''];
      if (b) { want(b.model, b.rig, 1); for (const p of b.phases) { if (p.model) want(p.model, b.rig, 1); for (const m of p.minions ?? []) enemy(m, 4); } }
    }
    for (const id of config.survivalPool ?? []) enemy(id, 4);
    for (const [name, x] of need) await this.pool.warm(name, x.rig, x.n);
  }

  private onEvent(e: SimEvent): void {
    if (e.type === 'disarm') { const v = this.enemies.get(e.enemy); if (v) v.view.look.flash = 1; }
    if (e.type === 'boss_phase' && this.boss) this.boss.shake = 1;
  }

  // ---------------------------------------------------------------- enemies
  private updateEnemy(e: Enemy, dt: number, decals: GroundDecals, markers: Markers): void {
    let ev = this.enemies.get(e);
    if (!ev) {
      const view = this.pool.take(e.def.model);
      if (!view) return;
      ev = { view, state: '', spin: Math.random() < 0.5 ? 1 : -1 };
      this.enemies.set(e, ev);
      view.look.holo = HOLO.has(e.def.model) ? 0.85 : 0;
      if (e.def.tint) view.look.tint.set(e.def.tint);
    }
    const { view } = ev, look = view.look, h = e.height;
    this.animate(e, ev);
    const duck = (1 - e.exposure) * h * 0.52, dead = !e.alive;
    view.root.position.set(e.pos.x, e.pos.y - duck, e.pos.z);
    view.root.rotation.y = e.yaw;
    view.root.scale.setScalar(e.scale);
    if (dead) { const k = clamp01(e.stateTime / 1.35); look.dissolve = clamp01((k - 0.28) * 1.45); if (Math.random() < dt * 26 && k > 0.25) this.particles.emit({ at: this.v.set(e.pos.x, e.pos.y + h * Math.random() * 0.7, e.pos.z), count: 1, color: ['#54f0d8', '#ff4fa0', '#ffd23a'], shape: 1, size: 0.09, speed: 0.6, up: 1.6, gravity: -1.2, life: 0.7, jitter: h * 0.2, spin: 5 }); }
    look.flash = Math.max(e.flash * 0.9, damp(look.flash, 0, 10, dt));
    look.opacity = e.opacity;
    look.heat = damp(look.heat, e.burn > 0 ? 1 : 0, 8, dt);
    look.ice = damp(look.ice, e.frozen > 0 ? 1 : 0, 10, dt);
    if (e.burn > 0 && Math.random() < dt * 22) this.particles.emit({ at: this.v.set(e.pos.x, e.pos.y + h * (0.3 + Math.random() * 0.5), e.pos.z), count: 1, color: ['#ff7a1a', '#ffc04a'], size: 0.24, speed: 0.4, up: 1.5, gravity: -1.5, life: 0.45, jitter: 0.18, grow: -0.5 });
    view.mixer.update(e.frozen > 0 ? 0 : dt * (e.slow > 0 ? 0.5 : 1));
    if (!dead) {
      decals.blob(e.pos, e.def.hover ? e.frame.pos.y : e.home.y < e.pos.y ? e.home.y : Math.max(e.pos.y, e.frame.pos.y), h * (e.def.rig === 'quad' ? 1.4 : 0.75), (e.def.hover ? 0.35 : 0.62) * e.opacity);
      if (e.telegraph > 0) markers.add(this.v.set(e.pos.x, e.pos.y - duck + h * 0.82, e.pos.z), Math.max(0.85, h * 0.62) * (1 + (1 - e.telegraph) * 0.25), 0, e.telegraph);
    }
  }

  private animate(e: Enemy, ev: EnemyView): void {
    const v = ev.view, d = e.def, quad = d.rig === 'quad', hover = !!d.hover, hop = HOPPERS.has(d.model), changed = ev.state !== e.state;
    ev.state = e.state;
    const rest = quad ? 'idle' : hover ? 'float' : 'idle', go = quad ? 'run' : hop ? 'hop' : hover ? 'float' : e.state === 'rush' || e.state === 'flee' ? 'run' : 'walk';
    switch (e.state) {
      case 'enter': v.play(e.socket.entry === 'walk' ? go : rest); break;
      case 'rush': case 'move': case 'flee': v.play(go, { speed: e.state === 'move' ? 1.15 : 1.35 }); break;
      case 'aim': v.play(quad ? 'roar' : d.attack === 'gun' || d.attack === 'beam' ? 'aim' : hover || d.attack === 'curse' || d.attack === 'summon' ? 'float_attack' : 'aim', { fade: 0.18, speed: quad ? 0.7 : 1 }); break;
      case 'attack': if (changed) v.play(quad ? 'melee' : d.attack === 'throw' ? 'throw' : d.attack === 'gun' ? 'fire' : 'float_attack', { once: true, restart: true, fade: 0.05 }); break;
      case 'strike': if (changed) v.play('melee', { once: true, restart: true, seconds: Math.max(0.5, this.sim.telegraph(0.75) * 1.25), fade: 0.1 }); break;
      case 'stunned': v.play('stun'); break;
      case 'cover': case 'reload': v.play(quad ? 'idle' : 'brace'); break;
      case 'defeated': if (changed) v.play(!quad && ev.spin > 0 && !hover ? 'death_spin' : 'death', { once: true, restart: true, fade: 0.06, speed: 1.35 }); break;
      default: v.play(rest);
    }
  }

  // ---------------------------------------------------------------- boss
  private updateBoss(dt: number, decals: GroundDecals, markers: Markers): void {
    const b = this.sim.boss;
    if (!b) return;
    const model = b.phaseDef.model ?? b.def.model;
    if (!this.boss || this.boss.sim !== b || (this.boss.model !== model && b.state !== 'shift')) {
      const view = this.pool.take(model);
      if (!view) return;
      if (this.boss) this.pool.give(this.boss.view);
      this.boss = { sim: b, view, model, state: '', shake: 0 };
    }
    const B = this.boss, v = B.view, look = v.look, quad = b.def.rig === 'quad', hop = HOPPERS.has(b.def.model), changed = B.state !== `${b.state}:${b.attack}`;
    B.state = `${b.state}:${b.attack}`;
    const rest = quad ? 'idle' : b.def.hover ? 'float' : 'idle';
    if (changed) switch (b.state) {
      case 'intro': v.play('roar', { once: true, seconds: 2.3 }); break;
      case 'idle': v.play(hop ? 'hop' : rest, { fade: 0.25 }); break;
      case 'windup': {
        const clip = { volley: quad ? 'roar' : 'aim', rain: quad ? 'roar' : 'taunt', beam: quad ? 'roar' : 'brace', summon: quad ? 'roar' : 'taunt', scream: 'roar', slam: 'slam', sweep: 'sweep', charge: 'run' }[b.attack!];
        const swing = b.attack === 'slam' || b.attack === 'sweep';
        // Swing clips peak around 55 percent in, which should land just as the attack starts.
        v.play(clip, swing ? { once: true, restart: true, seconds: Math.max(0.8, this.sim.telegraph(1.65) / b.phaseDef.tempo) * 1.55, fade: 0.2 } : { restart: true, fade: 0.2 });
        break;
      }
      case 'attack': if (b.attack === 'volley') v.play(quad ? 'melee' : 'throw', { speed: 1.5 }); else if (b.attack === 'charge') v.play('run', { speed: 1.8 }); else if (b.attack === 'scream') v.play('roar', { once: true, restart: true }); break;
      case 'open': case 'finisher': v.play('stun', { fade: 0.2 }); break;
      case 'shift': v.play('roar', { once: true, restart: true, seconds: 2.2 }); break;
      case 'defeated': v.play('death', { once: true, restart: true, seconds: 2.2 }); break;
    }
    B.shake = damp(B.shake, 0, 1.6, dt);
    const j = B.shake * 0.12;
    v.root.position.set(b.pos.x + (Math.random() - 0.5) * j, b.pos.y, b.pos.z + (Math.random() - 0.5) * j);
    v.root.rotation.y = b.yaw;
    const appear = b.state === 'intro' ? clamp01(1 - b.stateTime / 1.3) : b.state === 'shift' ? 0.32 * Math.sin(clamp01(b.stateTime / 2.2) * Math.PI) : 0;
    look.dissolve = b.state === 'defeated' ? clamp01((b.stateTime - 0.9) / 1.7) : appear;
    look.flash = b.flash * 0.7;
    look.heat = damp(look.heat, b.phase * 0.12 + (b.state === 'windup' ? b.telegraph * 0.3 : 0), 5, dt);
    v.mixer.update(dt);
    if (b.state !== 'defeated') decals.blob(b.pos, b.frame.pos.y, b.def.height * 0.85, 0.7);
    else if (b.stateTime > 0.5 && b.stateTime < 2.6) this.particles.emit({ at: this.v.set(b.pos.x, b.pos.y + b.def.height * Math.random(), b.pos.z), count: 5, color: ['#54f0d8', '#ff4fa0', '#ffd23a'], shape: 1, size: 0.26, speed: 2, up: 2.2, gravity: -1, life: 1, jitter: b.def.height * 0.3, spin: 6 });
    if (b.invulnerable) return;
    const eye = this.sim.rail.camera.position;
    b.phaseDef.weakPoints.forEach((w, i) => {
      const at = b.weakPosition(i, this.v), dir = eye.clone().sub(at).normalize();
      at.addScaledVector(dir, w.radius + 0.3);
      if (b.state === 'finisher') { if (b.marks[i]) markers.add(at, w.radius * 3.4, 2, b.telegraph, 1.3); }
      else markers.add(at, w.radius * 2.7, 1, b.open ? 1 : 0, b.open ? 1.2 : 0.55);
    });
  }

  // ---------------------------------------------------------------- props, pickups, projectiles
  private item(uid: number, kit: string): Group {
    let g = this.items.get(uid);
    if (g) return g;
    g = this.itemPool.get(kit)?.pop();
    if (!g) {
      g = new Group();
      g.userData['kit'] = kit;
      for (const p of this.assets.kit(kit).parts) { const m = new Mesh(p.geometry, this.mats.forWorld(p.slot, p.pbr)); m.castShadow = this.shadows && p.slot !== 'glow'; g.add(m); }
    }
    g.scale.setScalar(1); g.rotation.set(0, 0, 0);
    this.items.set(uid, g);
    this.root.add(g);
    return g;
  }
  private readonly seen = new Set<number>();

  private updateProp(o: Prop): void {
    if (o.broken) return;
    this.seen.add(o.uid);
    const fresh = !this.items.has(o.uid), g = this.item(o.uid, PROP_KIT[o.type]);
    const low = o.type === 'telolet_bus' ? 1.5 : o.type === 'lamp' ? 0 : o.r;
    if (fresh) { g.rotation.y = o.yaw + (o.type === 'telolet_bus' ? 0 : 0.2 * Math.sin(o.uid)); g.scale.setScalar(o.type === 'gas_melon' ? 1.15 : 1); }
    g.position.set(o.pos.x, o.pos.y - low, o.pos.z);
    // The bus door and front face the player; honking is a target, so keep it lively.
    if (o.type === 'telolet_bus') g.position.y += Math.sin(this.time * 22) * 0.012;
  }
  private updatePickup(k: Pickup): void {
    this.seen.add(k.uid);
    const g = this.item(k.uid, k.type);
    g.position.set(k.pos.x, k.pos.y + Math.sin(this.time * 3 + k.uid) * 0.08 - 0.15, k.pos.z);
    g.rotation.y = this.time * 2.4;
    g.scale.setScalar((k.type === 'collectible' ? 1.25 : 1.5) * Math.min(1, k.life * 2));
    if (Math.random() < 0.06) this.particles.emit({ at: k.pos, count: 1, color: k.type === 'collectible' ? '#ff6ab8' : '#ffe08a', size: 0.1, speed: 0.3, up: 0.5, gravity: 0, life: 0.8, jitter: 0.35 });
  }
  private updateProjectile(s: Projectile): void {
    this.seen.add(s.uid);
    const kit = this.assets.kits.has(`p_${s.kind}`) ? `p_${s.kind}` : 'p_ball', g = this.item(s.uid, kit), last = this.v.copy(g.position);
    g.position.copy(s.pos);
    if (['arrow', 'ice', 'splinter'].includes(s.kind) && s.t > 0.02) g.lookAt(last.multiplyScalar(-1).addScaledVector(s.pos, 2)); else g.quaternion.multiply(this.quat.setFromAxisAngle(AXIS, 0.13));
    g.scale.setScalar(s.r / 0.2);
  }

  update(wdt: number, decals: GroundDecals, markers: Markers): void {
    const s = this.sim;
    this.time += wdt;
    this.seen.clear();
    for (const e of s.enemies) this.updateEnemy(e, wdt, decals, markers);
    for (const [e, v] of this.enemies) if (e.removed || !s.enemies.includes(e)) { this.enemies.delete(e); this.pool.give(v.view); }
    this.updateBoss(wdt, decals, markers);
    for (const c of s.civilians) this.updateCivilian(c, wdt, decals);
    for (const [c, v] of this.civilians) if (!s.civilians.includes(c)) { this.civilians.delete(c); this.pool.give(v); }
    for (const o of s.props) this.updateProp(o);
    for (const k of s.pickups) this.updatePickup(k);
    for (const p of s.projectiles) this.updateProjectile(p);
    for (const [uid, g] of this.items) if (!this.seen.has(uid)) {
      this.items.delete(uid); this.root.remove(g);
      const kit = g.userData['kit'] as string, list = this.itemPool.get(kit) ?? [];
      list.push(g); this.itemPool.set(kit, list);
    }
  }

  private updateCivilian(c: Civilian, dt: number, decals: GroundDecals): void {
    let v = this.civilians.get(c);
    if (!v) { v = this.pool.take(CIV_MODEL[c.type] ?? 'civ_tourist') ?? undefined; if (!v) return; this.civilians.set(c, v); }
    v.play(c.state === 'panic' ? 'panic' : c.state === 'saved' ? 'cheer' : 'hit', { once: c.state === 'hit' });
    v.root.position.copy(c.pos);
    const eye = this.sim.rail.camera.position;
    v.root.rotation.y = Math.atan2(eye.x - c.pos.x, eye.z - c.pos.z) + c.yaw;
    v.look.flash = c.state === 'hit' ? clamp01(1 - c.time * 3) : 0;
    v.look.opacity = c.state === 'panic' ? 1 : clamp01((2.4 - c.time) * 2);
    v.mixer.update(dt);
    decals.blob(c.pos, c.pos.y, 1.2);
  }
  /** World position of the boss, if one is on stage. */
  get bossView(): ActorView | null { return this.boss?.view ?? null; }
}
