import { Box3, Group, Mesh, MeshBasicMaterial, PlaneGeometry, Vector3, type PerspectiveCamera } from 'three';
import type { GameSim } from '../combat/GameSim';
import type { Assets } from '../engine/Assets';
import { clamp01, lerp, smooth } from '../engine/math';
import { RailPath, type RailFrame } from '../camera/RailPath';
import type { World } from '../scenes/World';
import { U } from '../shaders/globals';
import { type Materials, additive } from '../shaders/materials';
import { t, type Node } from '../shaders/tsl';
import type { Beams } from './Beams';
import type { Particles } from './Particles';

interface Active { id: string; time: number; length: number; frame: RailFrame; group: Group | null; after: number; }
const KIT: Record<string, [kit: string, scale: number]> = {
  bus_crash: ['bus_tj', 1], statue_fall: ['ondel_statue', 1.6], ferris_wheel: ['ferris_wheel', 0.75], container_drop: ['container', 1], train_pass: ['mrt_train', 1],
};
/** Statues differ per region; the first kit found in the level's scenery wins. */
const STATUES = ['ondel_statue', 'bali_statue', 'totem', 'ruin_pillar', 'gunungan', 'crane', 'drill_rig'];

/** Big scripted moments. The simulation decides timing and damage; this class only stages them. */
export class SetPieces {
  readonly root = new Group();
  shake = 0;
  /** Extra white flash requested this frame, 0..1. */
  flash = 0;
  glitch = 0;
  private active: Active | null = null;
  /** Local bounds of the current prop, padded, so it can be hidden while the camera is inside it. */
  private readonly bounds = new Box3();
  private readonly wave: Mesh;
  private readonly waveLevel = t.uniform(0);

  constructor(private readonly assets: Assets, private readonly mats: Materials, private readonly sim: GameSim, private readonly world: World, private readonly particles: Particles, private readonly beams: Beams) {
    const d = t.uv().sub(t.vec2(0.5, 0)), crest = t.smoothstep(0.62, 0.98, d.y.add(t.sin(d.x.mul(40).add(t.time.mul(5))).mul(0.05)));
    const col: Node = t.mix(U.top.add(t.vec3(0.02, 0.1, 0.12)), t.vec3(0.8, 0.95, 1), crest).mul(this.waveLevel);
    this.wave = new Mesh(new PlaneGeometry(70, 9, 1, 1).translate(0, 4.5, 0), additive(col));
    this.wave.visible = false;
    this.root.add(this.wave);
    sim.on((e) => {
      if (e.type === 'environment') this.begin(e.event, e.seconds);
      if (e.type === 'environment_impact') this.impact(e.event);
    });
  }

  private spawn(kit: string, scale: number): Group {
    const g = new Group();
    for (const p of this.assets.kit(kit).parts) { const m = new Mesh(p.geometry, this.mats.forWorld(p.slot, p.pbr)); m.castShadow = true; g.add(m); }
    g.scale.setScalar(scale);
    this.bounds.setFromObject(g).expandByScalar(1.4);
    this.bounds.min.divideScalar(scale); this.bounds.max.divideScalar(scale);
    this.root.add(g);
    return g;
  }

  private begin(id: string, length: number): void {
    this.clear();
    let spec = KIT[id];
    if (id === 'statue_fall') { const have = new Set(this.sim.config.environment.scatter.map((s) => s.kit)); const k = STATUES.find((x) => have.has(x)) ?? 'ondel_statue'; spec = [k, 5.4 / this.assets.kit(k).height]; }
    this.active = { id, time: 0, length, frame: this.sim.rail.frame(), group: spec ? this.spawn(spec[0], spec[1]) : null, after: 1.6 };
    if (id === 'blackout') { this.world.power = 0.05; this.world.flicker = 0; }
    if (id === 'glitch') this.glitch = 0.25;
    this.wave.visible = id === 'wave_surge';
  }

  private impact(id: string): void {
    const a = this.active, near = RailPath.place(this.sim.rail.frame(), 0, 0.4, 3.5);
    const heavy = id !== 'blackout' && id !== 'glitch' && id !== 'lightning';
    if (heavy) { this.shake = 1; this.particles.emit({ at: near, count: 46, color: id === 'wave_surge' ? ['#dff8ff', '#8fd8e8'] : ['#c8b8a0', '#8a7a6a'], speed: 6, up: 2.5, size: 0.7, grow: 1.2, life: 1.3, glow: id === 'wave_surge' ? 0.5 : 0.1, jitter: 2.2, gravity: 4 }); }
    if (heavy && id !== 'wave_surge') this.particles.emit({ at: near, count: 40, color: ['#ffd27a', '#ff8a3a'], speed: 11, shape: 2, size: 0.05, life: 0.6, bright: 3, jitter: 1.2 });
    if (id === 'lightning') { this.flash = 1; this.shake = 0.7; const f = this.sim.rail.frame(); for (const x of [-7, 5]) this.beams.add(RailPath.place(f, x * 1.6, 30, 30), RailPath.place(f, x, 0, 17), '#cfe4ff', 0.5, 0.35, 2.4); }
    if (id === 'blackout') { this.world.power = 1; this.flash = 0.35; }
    if (id === 'glitch') this.glitch = 1;
    if (a) a.time = Math.max(a.time, a.length);
  }

  /** `near` is a loose hint of how close the threat is, used by audio. */
  update(dt: number, cam: PerspectiveCamera): void {
    this.shake = Math.max(0, this.shake - dt * 1.7);
    this.flash = Math.max(0, this.flash - dt * 3.2);
    this.glitch = Math.max(0, this.glitch - dt * 0.7);
    const a = this.active;
    if (!a) return;
    a.time += dt;
    const k = clamp01(a.time / a.length), post = a.time - a.length, g = a.group, f = a.frame, at = new Vector3();
    if (post > a.after) { this.clear(); return; }
    switch (a.id) {
      case 'bus_crash': {
        const p = post > 0 ? 1 + post * 0.5 : k * k;
        g!.position.copy(RailPath.place(f, lerp(-9, 1.1, smooth(p)) - Math.max(0, post) * 9, 0, lerp(46, 5.5, p)));
        g!.rotation.set(0, f.yaw + Math.PI + Math.sin(a.time * 5) * 0.12 + smooth(k) * 0.65, Math.sin(a.time * 9) * 0.05);
        if (k > 0.3 && post < 0.2) this.particles.emit({ at: RailPath.place(f, lerp(-9, 1.1, smooth(p)), 0.2, lerp(46, 5.5, p)), count: 2, color: ['#ffc04a', '#ff7a2a'], speed: 6, shape: 2, size: 0.05, life: 0.45, bright: 3, jitter: 1 });
        break;
      }
      case 'statue_fall': case 'ferris_wheel': {
        const wheel = a.id === 'ferris_wheel', fall = wheel ? 0 : k ** 3;
        if (wheel) { const z = post > 0 ? 4 - post * 26 : lerp(52, 4, k * k); g!.position.copy(RailPath.place(f, lerp(-6, 0, k) - Math.max(0, post) * 8, 0, z)); g!.rotation.set(0, f.yaw + Math.PI / 2 + 0.35, 0); g!.children.forEach((c) => { c.position.set(0, 11, 0); c.rotation.z = a.time * 1.9; c.updateMatrix(); }); g!.children.forEach((c) => c.translateY(-11)); }
        else { g!.position.copy(RailPath.place(f, -5.2, 0, 8.2)); g!.rotation.set(0, f.yaw + 0.4, 0); g!.rotateX(0); g!.rotateZ(-fall * 1.5); g!.position.x += Math.sin(a.time * 40) * 0.03 * k; }
        if (k > 0.5 && Math.random() < 0.5) this.particles.emit({ at: RailPath.place(f, wheel ? 0 : -5, 0.3, 9), count: 2, color: ['#c8b8a0', '#8a7a6a'], speed: 2, up: 1.4, size: 0.6, grow: 1, life: 0.9, glow: 0, jitter: 1.6, gravity: 1 });
        break;
      }
      case 'container_drop': g!.position.copy(RailPath.place(f, 0.6, lerp(17, 0, k ** 3), 6.4)); g!.rotation.set(Math.sin(a.time * 2) * 0.1 * (1 - k), f.yaw + Math.PI / 2 + a.time * 0.12 * (1 - k), 0); break;
      case 'train_pass': g!.position.copy(RailPath.place(f, 2.6, 0, post > 0 ? 9 - post * 44 : lerp(95, 9, k))); g!.rotation.y = f.yaw + Math.PI; if (k > 0.6) this.shake = Math.max(this.shake, 0.35); break;
      case 'wave_surge': {
        const z = post > 0 ? 3 - post * 12 : lerp(60, 3, k * k);
        this.wave.position.copy(RailPath.place(f, 0, -1.4 + k * 0.8, z)); this.wave.rotation.y = f.yaw; this.waveLevel.value = 0.25 + k * 0.55 - Math.max(0, post) * 0.7;
        if (Math.random() < 0.8) this.particles.emit({ at: RailPath.place(f, (Math.random() - 0.5) * 26, 5.5 * k + 0.5, z - 1), count: 3, color: ['#dff8ff', '#a8e0ee'], speed: 3, up: 1, size: 0.45, life: 0.8, glow: 0.4, jitter: 1.4 });
        break;
      }
      case 'quake': this.shake = Math.max(this.shake, 0.25 + 0.55 * k); if (Math.random() < 0.6) this.particles.emit({ at: RailPath.place(f, (Math.random() - 0.5) * 14, 5 + Math.random() * 3, 5 + Math.random() * 12), count: 2, color: ['#a89880', '#6a5a4a'], speed: 0.8, size: 0.16, life: 1.4, glow: 0, gravity: 9, shape: 1, spin: 6 }); break;
      case 'lightning': if (post < 0 && Math.random() < dt * 5) { this.flash = Math.max(this.flash, 0.25); this.beams.add(at.copy(cam.position).add(new Vector3((Math.random() - 0.5) * 60, 34, -50)), cam.position.clone().add(new Vector3((Math.random() - 0.5) * 60, 6, -70)), '#a8c4ff', 0.4, 0.2, 3); } break;
      case 'blackout': if (post < 0) this.world.power = Math.random() < 0.02 ? 0.5 : 0.05; break;
      case 'glitch': this.glitch = Math.max(this.glitch, 0.2 + k * 0.35); break;
    }
    // A bus or train sweeping past would otherwise fill the view with its lit interior.
    if (g) { g.updateMatrixWorld(); g.visible = !this.bounds.containsPoint(g.worldToLocal(at.copy(cam.position))); }
  }

  private clear(): void {
    if (this.active?.group) this.root.remove(this.active.group);
    if (this.active?.id === 'blackout') this.world.power = 1;
    this.active = null;
    this.wave.visible = false;
  }
  dispose(): void { this.clear(); this.wave.geometry.dispose(); (this.wave.material as MeshBasicMaterial).dispose(); }
}
