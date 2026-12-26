import { Group, Mesh, type PerspectiveCamera, Scene, Vector3 } from 'three';
import type { WebGPURenderer } from 'three/webgpu';
import type { AudioEngine } from '../audio/AudioEngine';
import type { GameSim } from '../combat/GameSim';
import type { SimEvent } from '../combat/SimEvents';
import type { Element, RendererSettings } from '../contracts';
import { Beams } from '../effects/Beams';
import { GroundDecals } from '../effects/GroundDecals';
import { Markers } from '../effects/Markers';
import type { Overlay } from '../effects/Overlay';
import { Particles } from '../effects/Particles';
import { SetPieces } from '../effects/SetPieces';
import { Weather } from '../effects/Weather';
import type { Assets } from '../engine/Assets';
import type { Quality } from '../engine/Quality';
import { clamp01, damp } from '../engine/math';
import { Debris } from '../physics/Debris';
import { PostFx } from '../shaders/PostFx';
import { U, lightColor, lightPos } from '../shaders/globals';
import { Materials } from '../shaders/materials';
import { Actors } from './Actors';
import { WeaponView } from './WeaponView';
import { World } from './World';

export const ELEMENT_COLOR: Record<Element, string> = { none: '#ffe9b0', fire: '#ff7a2a', shock: '#8fd0ff', spirit: '#6affd8', cryo: '#a8f0ff', blast: '#ffb04a', spicy: '#ff4a3a' };
const GLITCH = ['#54f0d8', '#ff4fa0', '#ffd23a'];
const RIGHT = new Vector3(), UPV = new Vector3();

/** Owns the visible side of a mission and translates simulation events into light, particles, sound and shake. */
export class MissionScene {
  readonly scene = new Scene();
  readonly particles: Particles;
  private readonly mats: Materials;
  private readonly world: World;
  private readonly actors: Actors;
  private readonly weather: Weather;
  private readonly beams = new Beams();
  private readonly markers = new Markers();
  private readonly decals = new GroundDecals();
  private readonly pieces: SetPieces;
  private readonly debris: Debris;
  private readonly weapons = new Map<number, WeaponView>();
  private readonly signs = new Group();
  private post!: PostFx;
  private shake = 0;
  private muzzle = 0;
  private blast = 0;
  private hurt = 0;
  private flash = 0;
  private fade = 0;
  private glitch = 0;
  private time = 0;
  private readonly v = new Vector3();
  private ended = false;

  constructor(private readonly renderer: WebGPURenderer, private readonly assets: Assets, private readonly sim: GameSim, private readonly q: Quality, private readonly settings: RendererSettings, private readonly overlay: Overlay, private readonly audio: AudioEngine | null, /** Player whose weapon fills the screen in online co-op; null shows both local players. */ local: number | null = null) {
    this.mats = new Materials(q);
    this.world = new World(this.scene, assets, sim.config, q, this.mats, sim.rails);
    this.particles = new Particles(q.particles);
    this.actors = new Actors(assets, this.mats, sim, this.particles, q.shadows > 0);
    this.weather = new Weather(sim.config.environment, q.weather);
    this.pieces = new SetPieces(assets, this.mats, sim, this.world, this.particles, this.beams);
    this.debris = new Debris(q.debris, this.mats.world.body);
    const cam = sim.rail.camera, shown = local === null ? sim.players.slice(0, 2) : [sim.players[local]!];
    shown.forEach((p, i) => { const w = new WeaponView(assets, this.mats, p, i === 0 ? 1 : -1, shown.length > 1); this.weapons.set(p.index, w); cam.add(w.root); });
    this.scene.add(cam, this.actors.root, this.particles.mesh, this.beams.mesh, this.markers.mesh, this.decals.mesh, this.pieces.root, this.debris.mesh, this.signs);
    if (this.weather.mesh) this.scene.add(this.weather.mesh);
    if (sim.config.level.horror > 0.5) this.world.flicker = 0.25 * sim.config.level.horror;
    if (sim.has('darkness')) this.world.power = 0.25;
    sim.on((e) => this.onEvent(e));
  }

  async load(): Promise<void> {
    const y = this.sim.rail.frame().pos.y;
    await Promise.all([this.actors.warm(this.sim.config), this.debris.init(y)]);
    this.post = new PostFx(this.renderer, this.scene, this.sim.rail.camera, this.q, this.sim.config.environment);
    // Build pipelines behind the loading screen instead of during the first fight.
    this.world.update(0, this.sim.rail.camera, 0);
    this.actors.pool.showAll(true);
    await this.renderer.compileAsync(this.scene, this.sim.rail.camera);
    this.actors.pool.showAll(false);
  }

  // ---------------------------------------------------------------- events
  private onEvent(e: SimEvent): void {
    const P = this.particles;
    switch (e.type) {
      case 'shot': {
        const color = ELEMENT_COLOR[e.element], w = this.weapons.get(e.player), from = w ? w.muzzle(new Vector3()) : e.from.clone().setY(e.from.y - 0.5);
        if (e.weapon) {
          w?.fire(e.sound === 'cannon' || e.sound === 'ultimate' || e.sound === 'launcher' ? 1.5 : e.sound === 'shotgun' ? 1.2 : e.sound === 'revolver' ? 1 : e.sound === 'smg' || e.sound === 'flamethrower' ? 0.35 : 0.65);
          this.overlay.shot(e.player);
          this.muzzle = 1;
          lightPos[0]!.set(from.x, from.y, from.z, 13); lightColor[0]!.copy(this.color4(color));
          P.emit({ at: from, count: 4, color: [color, '#ffffff'], speed: 1.4, dir: this.v.copy(e.to).sub(from).normalize(), size: 0.1, life: 0.07, gravity: 0, bright: 2.2, spread: 0.6, jitter: 0.01 });
          this.audio?.weapon(e.sound, e.player);
          if (this.q.debris > 40 && ['pistol', 'smg', 'rifle', 'shotgun'].includes(e.sound)) { RIGHT.set(1, 0, 0).applyQuaternion(this.sim.rail.camera.quaternion); this.debris.burst(from.clone().addScaledVector(RIGHT, 0.06), 1, [e.sound === 'shotgun' ? '#c4302a' : '#d8a840'], 0.035, 1.5, RIGHT); }
        }
        if (e.sound === 'flamethrower') { const d = e.to.clone().sub(from).normalize(); P.emit({ at: from, count: 5, color: ['#ff6a1a', '#ffb03a', '#ff3a1a'], speed: 17, dir: d, spread: 0.1, size: 0.16, grow: 5, life: 0.45, gravity: -1.5, drag: 1.2, jitter: 0.03 }); }
        else if (e.element === 'shock') this.beams.add(from, e.to, color, 0.09, 0.14, 0.45);
        else if (e.element === 'spirit') { this.beams.add(from, e.to, color, 0.16, 0.16); this.beams.add(from, e.to, '#ffffff', 0.03, 0.1); }
        else if (e.element === 'cryo') P.emit({ at: from, count: 3, color: ['#dffaff', '#8fe4ff'], speed: 20, dir: e.to.clone().sub(from).normalize(), spread: 0.06, size: 0.1, grow: 3, life: 0.4, gravity: 0, drag: 0.6 });
        else this.beams.add(from, e.to, color, 0.035, 0.07);
        if (e.surface === 'world') { this.decals.mark(e.to, 0.3); P.emit({ at: e.to, count: 5, color: ['#ffd89a', '#ffffff'], speed: 4, up: 1.5, shape: 2, size: 0.028, life: 0.28, bright: 2.5, jitter: 0.02 }); P.emit({ at: e.to, count: 2, color: '#9a9aa8', speed: 0.6, up: 0.6, size: 0.3, grow: 1.5, life: 0.6, glow: 0.05, gravity: 0 }); this.audio?.at('impact', e.to, 0.35); }
        if (e.surface === 'armor') { P.emit({ at: e.to, count: 8, color: ['#ffe0a0', '#ffffff'], speed: 6, shape: 2, size: 0.035, life: 0.3, bright: 3, jitter: 0.03 }); this.audio?.at('ricochet', e.to, 0.5); }
        break;
      }
      case 'hit': {
        const head = e.zone === 'head' || e.weak;
        P.emit({ at: e.at, count: head ? 14 : 7, color: e.element === 'none' ? ['#ffffff', '#ffe08a', '#ff9a4a'] : [ELEMENT_COLOR[e.element], '#ffffff'], speed: head ? 5 : 3.4, shape: 2, size: 0.04, life: 0.3, bright: 2.4, jitter: 0.05 });
        if (head) P.emit({ at: e.at, count: 1, color: '#fff0c0', speed: 0, shape: 3, size: 0.35, grow: 3.4, life: 0.22, gravity: 0, bright: 1.6 });
        if (e.amount > 0) { this.overlay.hit(e.player, head, false); this.overlay.number(e.at, String(Math.round(e.amount)), e.crit ? '#ff6ab8' : head ? '#ffc814' : '#ffffff', head || e.crit); }
        this.audio?.at(head ? 'hit_head' : 'hit', e.at, 0.7);
        break;
      }
      case 'enemy_down': {
        const at = e.enemy.pos.clone().setY(e.enemy.pos.y + e.enemy.height * 0.55), kind = e.enemy.def.kind;
        this.overlay.hit(0, e.zone === 'head', true);
        P.emit({ at, count: 16, color: GLITCH, shape: 1, speed: 3, up: 1.5, size: 0.12, life: 0.8, gravity: 2, spin: 8, jitter: 0.2 });
        if (kind === 'machine' || kind === 'construct') this.debris.burst(at, 9, kind === 'machine' ? ['#5a626e', '#ff8a2a', '#2a2e36'] : ['#8a7a68', '#5a4a3a'], 0.17, 3.2);
        if (kind === 'spirit') P.emit({ at, count: 10, color: ['#bfffe8', '#ffffff'], speed: 0.9, up: 2.4, size: 0.4, grow: 1.4, life: 1.1, gravity: -1.2, glow: 0.8, jitter: 0.3 });
        this.audio?.at(kind === 'machine' ? 'down_machine' : kind === 'spirit' ? 'down_spirit' : 'down', at, 0.8);
        break;
      }
      case 'disarm': { const at = e.enemy.pos.clone().setY(e.enemy.pos.y + e.enemy.height * 0.6); this.debris.burst(at, 1, ['#3a3f47'], 0.3, 4); P.emit({ at, count: 8, color: '#ffffff', speed: 5, shape: 2, size: 0.03, life: 0.25, bright: 3 }); this.audio?.at('disarm', at, 0.9); break; }
      case 'enemy_aim': this.audio?.at('aim', e.enemy.pos, 0.45); break;
      case 'enemy_rush': this.audio?.at('rush', e.enemy.pos, 0.6); break;
      case 'enemy_fire': {
        const p = e.at.clone(), eye = this.sim.rail.camera.position.clone();
        p.addScaledVector(this.v.copy(eye).sub(p).normalize(), e.enemy.height * 0.3);
        if (e.enemy.def.attack === 'gun' || e.enemy.def.attack === 'beam') { const miss = e.hit ? 0.25 : 1.6; eye.x += (Math.random() - 0.5) * miss; eye.y += (Math.random() - 0.3) * miss - 0.15; this.beams.add(p, eye, e.enemy.def.attack === 'beam' ? '#ff4a5a' : '#ffb05a', e.enemy.def.attack === 'beam' ? 0.14 : 0.06, 0.12); P.emit({ at: p, count: 6, color: ['#ffd27a', '#ffffff'], speed: 1.6, size: 0.24, life: 0.09, gravity: 0, bright: 2.4 }); this.audio?.at('enemy_shot', p, 0.8); }
        else { P.emit({ at: p, count: 22, color: ['#a86aff', '#ff4fa0'], speed: 3, size: 0.3, life: 0.7, gravity: -1, jitter: 0.3 }); P.emit({ at: p, count: 2, color: '#a86aff', speed: 0, shape: 3, size: 0.8, grow: 5, life: 0.5, gravity: 0 }); this.audio?.at('curse', p, 0.8); }
        break;
      }
      case 'enemy_strike': if (e.hit) this.shake = Math.max(this.shake, 0.5); this.audio?.at('swing', e.enemy.pos, 0.9); break;
      case 'teleport': for (const p of [e.at, e.to]) P.emit({ at: p.clone().setY(p.y + 1), count: 14, color: GLITCH, shape: 1, speed: 1.6, up: 1, size: 0.14, life: 0.5, gravity: 0, jitter: 0.5, spin: 7 }); this.audio?.at('teleport', e.to, 0.6); break;
      case 'explosion': {
        const c = ELEMENT_COLOR[e.element];
        this.blast = 1; lightPos[1]!.set(e.at.x, e.at.y + 0.6, e.at.z, 9 + e.radius * 3); lightColor[1]!.copy(this.color4(c, 1.5));
        P.emit({ at: e.at, count: 26, color: [c, '#ffe9a0', '#ff6a2a'], speed: e.radius * 2.1, size: 0.55, grow: 1.1, life: 0.5, gravity: -1, drag: 3.4, bright: 1.6, jitter: 0.25 });
        P.emit({ at: e.at, count: 14, color: ['#3a3440', '#5a5058'], speed: e.radius * 0.9, up: 1.6, size: 1, grow: 1.4, life: 1.5, glow: 0, gravity: -0.8, drag: 2, jitter: 0.4 });
        P.emit({ at: e.at, count: 30, color: ['#ffd27a', '#ffffff'], speed: 12, shape: 2, size: 0.05, life: 0.6, bright: 3 });
        P.emit({ at: e.at, count: 1, color: '#fff0c0', speed: 0, shape: 3, size: e.radius * 0.6, grow: 3, life: 0.3, gravity: 0, bright: 1.5 });
        const d = e.at.distanceTo(this.sim.rail.camera.position);
        this.shake = Math.max(this.shake, clamp01(1.4 - d / 22)); this.decals.mark(this.v.copy(e.at).setY(this.sim.rail.frame().pos.y), e.radius * 0.9);
        this.audio?.at('explosion', e.at, 1);
        break;
      }
      case 'chain': this.beams.add(e.from, e.to, '#8fd0ff', 0.12, 0.2, 0.6); break;
      case 'projectile': this.audio?.at('throw', e.projectile.from, 0.6); break;
      case 'projectile_down': P.emit({ at: e.projectile.pos, count: 14, color: ['#ffffff', '#ffe08a'], speed: 4, shape: 2, size: 0.04, life: 0.3, bright: 2.4 }); this.debris.burst(e.projectile.pos, 3, ['#c4a86a', '#8a8a98'], 0.1, 3); this.audio?.at('break', e.projectile.pos, 0.8); break;
      case 'prop_broken': {
        const c = { gas_melon: ['#2f9a4a'], gerobak_bakso: ['#2f8ad8', '#ff3b5a', '#e8dcc0'], telolet_bus: ['#2f7ad8'], crate: ['#b8864a', '#8a5a2a'], glass: ['#bfe8ff', '#ffffff'], atm: ['#d8202c', '#ffd23a', '#ffffff'], lamp: ['#fff2c0'] }[e.prop.type];
        this.debris.burst(e.prop.pos, e.prop.type === 'glass' ? 20 : 14, c, e.prop.type === 'glass' ? 0.13 : 0.24, 4);
        P.emit({ at: e.prop.pos, count: 12, color: c, speed: 3.4, shape: 1, size: 0.09, life: 0.7, spin: 8, glow: 0.4 });
        this.audio?.at(e.prop.type === 'glass' || e.prop.type === 'lamp' ? 'glass' : 'break', e.prop.pos, 0.9);
        break;
      }
      case 'telolet': this.audio?.ui('telolet'); for (let i = 0; i < 3; i++) P.emit({ at: e.at, count: 1, color: i % 2 ? '#ffd23a' : '#54e0ff', speed: 0, shape: 3, size: 1 + i, grow: 6, life: 0.6 + i * 0.25, gravity: 0 }); break;
      case 'pickup': P.emit({ at: e.pickup.pos, count: 22, color: ['#ffe08a', '#ffffff', '#54f0d8'], speed: 3, size: 0.12, life: 0.6, gravity: -1 }); this.audio?.ui(e.pickup.type === 'coin' ? 'coin' : 'pickup'); break;
      case 'player_hurt': this.hurt = Math.min(1, this.hurt + 0.35 + e.amount / 60); this.shake = Math.max(this.shake, 0.55); this.audio?.ui('hurt'); break;
      case 'dodged': this.audio?.ui('dodge'); break;
      case 'blocked': P.emit({ at: this.sim.rail.camera.position.clone().addScaledVector(this.sim.rail.frame().fwd, 0.9).setY(this.sim.rail.camera.position.y - 0.2), count: 12, color: ['#ffe0a0', '#c8b8a0'], speed: 3, shape: 2, size: 0.03, life: 0.3, bright: 2 }); this.shake = Math.max(this.shake, 0.3); this.audio?.ui('block'); break;
      case 'cover_broken': this.shake = 0.8; this.audio?.ui('glass_break'); break;
      case 'reload': this.audio?.ui('reload'); break;
      case 'reloaded': this.audio?.ui('reloaded'); break;
      case 'empty': this.audio?.ui('empty'); break;
      case 'weapon': this.audio?.ui('swap'); break;
      case 'special': this.flash = 0.5; this.audio?.ui('power'); break;
      case 'boss_intro': this.shake = 0.9; this.glitch = 0.6; this.audio?.ui('boss_roar'); break;
      case 'boss_windup': this.audio?.ui(e.counter === 'shoot' ? 'warn_shoot' : e.counter === 'dodge' ? 'warn_dodge' : 'warn_cover'); break;
      case 'boss_attack': this.bossAttack(e.attack); break;
      case 'boss_phase': this.shake = 1; this.glitch = 0.8; this.flash = 0.4; this.audio?.ui('boss_roar'); break;
      case 'boss_interrupted': this.flash = 0.25; this.audio?.ui('stagger'); break;
      case 'finisher_start': this.audio?.ui('finisher'); break;
      case 'finisher_mark': this.flash = 0.2; this.audio?.ui('mark'); break;
      case 'boss_down': this.flash = 0.8; this.shake = 1; this.glitch = 0.7; this.audio?.ui(e.perfect ? 'perfect' : 'boss_down'); break;
      case 'environment': this.audio?.ui(e.event === 'glitch' ? 'glitch' : e.event === 'blackout' ? 'power_down' : `event_${e.event}`); break;
      case 'environment_impact': this.shake = Math.max(this.shake, e.event === 'glitch' ? 0.3 : 0.9); this.audio?.ui(e.event === 'lightning' ? 'thunder' : e.event === 'glitch' ? 'glitch' : e.event === 'blackout' ? 'power_up' : 'crash'); break;
      case 'scare': this.scare(e.kind); break;
      case 'duel_draw': this.flash = 0.3; this.audio?.ui('draw'); break;
      case 'duel_start': this.audio?.ui('duel'); break;
      case 'branch_start': this.showSigns(); break;
      case 'branch_end': {
        this.signs.clear();
        const rail = this.sim.config.level.encounters.flatMap((x) => x.options ?? []).find((o) => o.id === e.id)?.rail;
        // The city rearranges itself: the glitch hides the swap to the other route.
        if (rail) { this.glitch = 1; this.flash = 0.35; this.world.setRail(rail); this.audio?.ui('glitch'); }
        break;
      }
      case 'music': this.audio?.mood(e.mood); break;
      case 'state': if (e.state === 'complete') this.ended = true; break;
      default: break;
    }
  }

  private color4(hex: string, k = 1): { x: number; y: number; z: number; w: number } & Parameters<(typeof lightColor)[number]['copy']>[0] {
    const n = parseInt(hex.slice(1), 16), f = (v: number) => (v / 255) ** 2.2 * 2.6 * k;
    return { x: f((n >> 16) & 255), y: f((n >> 8) & 255), z: f(n & 255), w: 0 };
  }

  private bossAttack(attack: string): void {
    const b = this.sim.boss;
    if (!b) return;
    const eye = this.sim.rail.camera.position, front = b.pos.clone().addScaledVector(this.v.copy(eye).sub(b.pos).setY(0).normalize(), b.def.height * 0.5);
    if (attack === 'slam' || attack === 'charge') { this.shake = 1; this.particles.emit({ at: front, count: 34, color: ['#c8b8a0', '#8a7a6a'], speed: 7, up: 1, size: 0.9, grow: 1.2, life: 1.1, glow: 0, drag: 2.5, jitter: 0.8 }); this.particles.emit({ at: front.clone().setY(front.y + 0.3), count: 2, color: '#ffd27a', speed: 0, shape: 3, size: 3, grow: 4, life: 0.4, gravity: 0 }); this.audio?.at('crash', front, 1); }
    else if (attack === 'beam') { const at = b.weakPosition(0, new Vector3()); for (let i = 0; i < 3; i++) this.beams.add(at, eye.clone().add(new Vector3((i - 1) * 0.5, -0.25, 0)), '#ff4a7a', 0.5, 1.5); this.audio?.at('beam', at, 1); }
    else if (attack === 'scream') { for (let i = 0; i < 4; i++) this.particles.emit({ at: b.pos.clone().setY(b.pos.y + b.def.height * 0.8), count: 1, color: '#c08aff', speed: 0, shape: 3, size: 1.5 + i, grow: 7, life: 0.7 + i * 0.15, gravity: 0 }); this.shake = 0.6; this.audio?.ui('scream'); }
    else if (attack === 'sweep') this.audio?.at('swing', front, 1);
    else this.audio?.at('throw', front, 1);
  }

  private scare(kind: string): void {
    this.glitch = 0.5; this.world.power = 0.15;
    setTimeout(() => { this.world.power = 1; }, kind === 'false_end' ? 1400 : 700);
    const f = this.sim.rail.frame(), at = f.pos.clone().addScaledVector(f.fwd, 4.5).addScaledVector(f.right, kind === 'mirror' ? -1.6 : 1.6);
    const ghost = this.actors.pool.take('kuntilanak') ?? this.actors.pool.take('pocong') ?? this.actors.pool.take('shadow');
    if (ghost && kind !== 'whisper') {
      ghost.root.position.copy(at); ghost.root.rotation.y = Math.atan2(f.pos.x - at.x, f.pos.z - at.z); ghost.play('float_attack'); ghost.look.opacity = 0.85;
      const start = this.time, tick = () => { const k = (this.time - start) / 0.9; ghost.mixer.update(0.016); ghost.look.opacity = 0.85 * (1 - k); ghost.root.position.addScaledVector(f.fwd, -0.03); if (k < 1 && this.scene.parent === null) requestAnimationFrame(tick); else this.actors.pool.give(ghost); };
      requestAnimationFrame(tick);
    } else if (ghost) this.actors.pool.give(ghost);
    this.audio?.ui(kind === 'whisper' ? 'whisper' : 'scare');
  }

  private showSigns(): void {
    const cam = this.sim.rail.frame();
    this.sim.director.choice?.forEach((o, i) => {
      const g = new Group();
      for (const p of this.assets.kit('branch_sign').parts) g.add(new Mesh(p.geometry, this.mats.forWorld(p.slot, p.pbr)));
      g.position.set(o.pos.x, o.pos.y - 2.4, o.pos.z); g.rotation.y = cam.yaw; g.scale.set(i === 0 ? -1 : 1, 1, 1);
      this.signs.add(g);
    });
  }

  // ---------------------------------------------------------------- frame
  update(dt: number): void {
    const s = this.sim, cam = s.rail.camera, wdt = s.state === 'down' ? 0 : dt * s.timeScale;
    this.time += dt;
    this.fade = damp(this.fade, this.ended ? 0.25 : 1, this.ended ? 1.2 : 2.5, dt);
    this.pieces.update(wdt, cam);
    // Shake is added after the simulation has used the camera for aiming, and removed again before the next step.
    const k = Math.max(this.shake, this.pieces.shake) * this.settings.shake, a = this.time;
    this.shake = Math.max(0, this.shake - dt * 2.4);
    this.offset.set((Math.sin(a * 47) + Math.sin(a * 31.7)) * 0.018 * k * k, (Math.sin(a * 53) + Math.sin(a * 29.3)) * 0.02 * k * k, Math.sin(a * 41) * 0.012 * k * k);
    cam.rotateX(this.offset.y); cam.rotateY(this.offset.x); cam.rotateZ(this.offset.z);
    cam.updateMatrixWorld();

    this.muzzle = Math.max(0, this.muzzle - dt * 16); this.blast = Math.max(0, this.blast - dt * 3);
    if (this.muzzle <= 0) lightColor[0]!.setScalar(0);
    if (this.blast <= 0) lightColor[1]!.setScalar(0); else lightColor[1]!.multiplyScalar(Math.exp(-5 * dt));

    this.world.update(dt, cam, s.rail.u);
    this.decals.begin(); this.markers.begin();
    this.actors.update(wdt, this.decals, this.markers);
    if (s.boss?.alive && s.boss.state === 'windup' && Math.random() < dt * 40) this.particles.emit({ at: s.boss.weakPosition(0, this.v), count: 1, color: ['#ff4a5a', '#ffc04a'], speed: 1.4, size: 0.16, life: 0.4, gravity: 0, jitter: 0.6 });
    this.markers.end(); this.decals.end();
    this.weapons.forEach((w, i) => w.update(dt, s.players[i]!, s.rail.moving, s.rail.crouch, s.rail.sway));
    this.weather.update(cam);
    cam.matrixWorld.extractBasis(RIGHT, UPV, this.v);
    this.particles.update(wdt, RIGHT, UPV);
    this.beams.update(dt);
    this.debris.setGround(s.rail.frame().pos.y); this.debris.update(wdt);
    this.overlay.update(dt, s, cam, s.state === 'run' || s.state === 'intro');

    const low = clamp01(1 - s.health / (s.maxHealth * 0.35)) * 0.45 * (0.75 + 0.25 * Math.sin(a * 5));
    this.hurt = damp(this.hurt, 0, 3.2, dt); this.flash = Math.max(0, this.flash - dt * 2.6); this.glitch = Math.max(0, this.glitch - dt * 0.9);
    const p = this.post, flashy = this.settings.flashes ? 1 : 0.18, gl = Math.max(this.glitch, this.pieces.glitch) * (this.settings.flashes ? 1 : 0.35);
    p.hurt.value = Math.max(this.hurt, low); p.fear.value = damp(p.fear.value, s.fear, 3, dt); p.glitch.value = gl; U.glitch.value = gl;
    p.flash.value = Math.max(this.flash, this.pieces.flash) * 0.5 * flashy; p.focus.value = damp(p.focus.value, s.timeScale < 0.7 ? 1 : 0, 6, dt); p.fade.value = this.fade;
    this.audio?.listen(cam, s.fear, s.timeScale);
  }
  private readonly offset = new Vector3();
  /** Undo the shake so aiming next frame uses the true camera. */
  settle(): void { const c: PerspectiveCamera = this.sim.rail.camera; c.rotateZ(-this.offset.z); c.rotateY(-this.offset.x); c.rotateX(-this.offset.y); c.updateMatrixWorld(); }
  render(): void { this.post.render(); }

  dispose(): void {
    this.post?.dispose(); this.pieces.dispose(); this.debris.dispose(); this.weather.dispose(); this.world.dispose();
    this.particles.dispose(); this.beams.dispose(); this.markers.dispose(); this.decals.dispose(); this.mats.dispose();
    this.scene.clear();
  }
}
