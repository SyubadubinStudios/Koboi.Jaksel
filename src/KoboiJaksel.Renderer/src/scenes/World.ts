import { Color, DirectionalLight, DynamicDrawUsage, Fog, Group, HemisphereLight, InstancedBufferAttribute, InstancedMesh, type Material, Matrix4, Mesh, Object3D, type PerspectiveCamera, Quaternion, type Scene, type Texture, Vector3 } from 'three';
import type { Node as ThreeNode } from 'three/webgpu';
import type { RailPath } from '../camera/RailPath';
import type { EnvironmentDef, MissionConfig } from '../contracts';
import type { Assets } from '../engine/Assets';
import type { Quality } from '../engine/Quality';
import { clamp01, damp } from '../engine/math';
import { U, lightColor, lightPos, sceneFog } from '../shaders/globals';
import { groundMaterial, shoulderMaterial, wallMaterial } from '../shaders/ground';
import type { Materials } from '../shaders/materials';
import { type Backdrop, createSky, skyReflection } from '../shaders/sky';
import { t, type Node } from '../shaders/tsl';
import { type LampSpot, type Placed, placeKits, terrain } from './placement';
import { ribbon } from './ribbon';
import { Halos } from '../effects/Halos';

interface Section { ribbons: Group; kits: Map<string, Placed[]>; lamps: LampSpot[]; }
const UP = new Vector3(0, 1, 0);
const CITY = new Set([1, 2, 9]);

/** Static environment: sky, light, road, rooms and instanced kits. One Section per rail so branches can swap. */
export class World {
  readonly root = new Group();
  readonly sun: DirectionalLight;
  readonly sunDir: Vector3;
  private readonly sky: Mesh;
  private readonly sections = new Map<string, Section>();
  private active!: Section;
  private readonly batches = new Map<string, InstancedMesh[]>();
  private readonly halos: Halos;
  private readonly lampColor: Color;
  private readonly env: EnvironmentDef;
  private readonly owned: { dispose(): void }[] = [];
  private readonly view: number;
  private lastU = -1;
  /** Brightness multiplier for lamps and neon; set pieces lower it. */
  power = 1;
  flicker = 0;
  private readonly reflector: Node | null;

  constructor(private readonly scene: Scene, private readonly assets: Assets, config: MissionConfig, private readonly q: Quality, private readonly mats: Materials, rails: Record<string, RailPath>) {
    const env = (this.env = config.environment);
    this.view = Math.min(q.view, env.fog.far * 1.05);
    this.sunDir = new Vector3(...env.sky.sun).normalize();
    this.lampColor = new Color(env.lamps.color);
    this.setGlobals(env);

    const backdrop: Backdrop = env.layout === 'street' || CITY.has(config.level.chapter) ? 'city' : env.layout === 'open' || env.layout === 'water' ? 'hills' : 'none';
    this.sky = createSky(env, env.ground.type === 'seabed' ? 'none' : backdrop, q.grade === 'full');
    this.root.add(this.sky);

    this.sun = new DirectionalLight(new Color(env.sky.sunColor), env.sky.sunPower * 1.5);
    this.sun.position.copy(this.sunDir).multiplyScalar(40);
    if (q.shadows) {
      this.sun.castShadow = true;
      this.sun.shadow.mapSize.setScalar(q.shadowSize);
      const c = this.sun.shadow.camera, r = q.shadows === 2 ? 30 : 17;
      c.left = -r; c.right = r; c.top = r; c.bottom = -r; c.near = 1; c.far = 110;
      this.sun.shadow.bias = -0.0008; this.sun.shadow.normalBias = 0.05; this.sun.shadow.intensity = 0.8;
    }
    // The key light usually sits behind the enemies; a soft fill from the player's side keeps faces readable.
    const fill = new DirectionalLight(new Color(env.sky.horizon).lerp(new Color('#ffffff'), 0.55), 0.55 * env.sky.ambient);
    fill.position.set(-this.sunDir.x * 20 + 6, 14, 26);
    const hemi = new HemisphereLight(new Color(env.sky.horizon).lerp(new Color('#ffffff'), 0.55), new Color(env.ground.color).lerp(new Color('#404050'), 0.4), env.sky.ambient * (q.pbr ? 1.05 : 1.5));
    this.root.add(this.sun, this.sun.target, fill, fill.target, hemi);
    scene.fog = new Fog(env.fog.color, env.fog.near, env.fog.far);
    (scene as unknown as { fogNode: Node }).fogNode = sceneFog();
    if (q.pbr || q.name === 'medium') { const tex = skyReflection(env, this.sunDir); scene.environment = tex as Texture; scene.environmentIntensity = (q.pbr ? 0.65 : 0.55) * env.sky.ambient; this.owned.push(tex); }

    const main = rails[config.level.railPath]!;
    const flat = Math.abs(main.point(0).y - main.point(1).y) < 0.2 && Math.abs(main.point(0.5).y - main.point(0).y) < 0.2;
    this.reflector = q.reflections && flat && (env.ground.wet > 0.45 || env.ground.type === 'water') ? this.createReflector(main.point(0).y) : null;

    const road = this.own(groundMaterial(env, q, this.reflector)), side = this.own(shoulderMaterial(env, q));
    const shell = env.room ? { wall: this.own(wallMaterial(env, q, 'wall')), ceiling: this.own(wallMaterial(env, q, 'ceiling')) } : null;
    for (const [id, path] of Object.entries(rails)) this.sections.set(id, this.build(config, path, road, side, shell));
    this.setRail(config.level.railPath);
    this.createBatches();
    this.halos = new Halos(Math.max(...[...this.sections.values()].map((s) => s.lamps.length)), env.lamps.color, env.lamps.power);
    this.halos.set(this.active.lamps);
    this.root.add(this.halos.mesh);
    scene.add(this.root);
  }

  private own<T extends { dispose(): void }>(x: T): T { this.owned.push(x); return x; }

  private setGlobals(env: EnvironmentDef): void {
    U.fogColor.value.set(env.fog.color); U.fogNear.value = env.fog.near; U.fogFar.value = Math.min(env.fog.far, this.view);
    U.sunDir.value.copy(this.sunDir); U.glow.value.set(env.sky.glow); U.horizon.value.set(env.sky.horizon); U.top.value.set(env.sky.top);
    U.rim.value.set(env.sky.glow).lerp(new Color(env.sky.horizon), 0.35); U.rimPower.value = env.room ? 0.35 : 0.75;
    U.wet.value = env.weather === 'rain' ? env.ground.wet : env.ground.wet * 0.4; U.lamp.value = 1; U.glitch.value = 0;
    for (const p of lightPos) p.set(0, -999, 0, 1);
    for (const c of lightColor) c.setScalar(0);
  }

  private createReflector(y: number): Node {
    const r = t.reflector({ resolutionScale: 0.4, bounces: false, generateMipmaps: false });
    r.target.rotateX(-Math.PI / 2); r.target.position.y = y;
    this.root.add(r.target as Object3D);
    return r as ThreeNode;
  }

  private build(config: MissionConfig, path: RailPath, road: Material, side: Material, shell: { wall: Material; ceiling: Material } | null): Section {
    const env = this.env, w = env.ground.width / 2, ribbons = new Group(), lift = (x: number, s: number) => terrain(config, x, s);
    const add = (g: ReturnType<typeof ribbon>, m: Material) => { const mesh = new Mesh(this.own(g), m); mesh.receiveShadow = this.q.shadows > 0; mesh.frustumCulled = false; ribbons.add(mesh); };
    if (env.room) {
      const h = env.room.height, r = env.room.width / 2;
      add(ribbon(path, [-r, -w, 0, w, r].map((x) => ({ x, y: 0 }))), road);
      add(ribbon(path, [{ x: -r, y: h }, { x: -r, y: 0 }], { wall: true }), shell!.wall);
      add(ribbon(path, [{ x: r, y: 0 }, { x: r, y: h }], { wall: true }), shell!.wall);
      add(ribbon(path, [{ x: r, y: h }, { x: -r, y: h }]), shell!.ceiling);
    } else if (env.ground.type === 'water') {
      add(ribbon(path, [-110, -40, -12, 0, 12, 40, 110].map((x) => ({ x, y: -0.35 })), { step: 6 }), road);
    } else {
      const kerb = env.layout === 'street' ? 0.17 : 0;
      add(ribbon(path, [-w, -w * 0.5, 0, w * 0.5, w].map((x) => ({ x, y: 0 }))), road);
      const xs = [w, w, w + 2.5, w + 7, w + 15, w + 30, w + 75];
      add(ribbon(path, xs.map((x, i) => ({ x, y: i ? kerb : 0 })), { lift }), side);
      add(ribbon(path, [...xs].reverse().map((x, i) => ({ x: -x, y: i === xs.length - 1 ? 0 : kerb })), { lift }), side);
    }
    const { kits, lamps } = placeKits(config, path, (k) => {
      const kit = this.assets.kit(k), b = kit.box;
      return { halfX: Math.max(-b.min.x, b.max.x), halfZ: Math.max(-b.min.z, b.max.z), height: kit.height };
    });
    const groups = new Map<string, Placed[]>();
    for (const k of kits) { const g = groups.get(k.kit); if (g) g.push(k); else groups.set(k.kit, [k]); }
    ribbons.visible = false;
    this.root.add(ribbons);
    return { ribbons, kits: groups, lamps };
  }

  private createBatches(): void {
    const count = new Map<string, number>();
    for (const s of this.sections.values()) for (const [k, list] of s.kits) count.set(k, Math.max(count.get(k) ?? 0, list.length));
    for (const [name, n] of count) {
      const kit = this.assets.kit(name), cap = Math.min(n, 240);
      this.batches.set(name, kit.parts.map(({ geometry, slot, pbr }) => {
        const m = new InstancedMesh(geometry, this.mats.forWorld(slot, pbr), cap);
        m.instanceMatrix.setUsage(DynamicDrawUsage);
        m.count = 0; m.frustumCulled = false; m.castShadow = this.q.shadows === 2 && slot !== 'glow' && slot !== 'facade'; m.receiveShadow = this.q.shadows > 0 && slot !== 'glow';
        if ((slot === 'body' || slot === 'metal') && [...this.sections.values()].some((s) => s.kits.get(name)?.some((k) => k.tint))) m.instanceColor = new InstancedBufferAttribute(new Float32Array(cap * 3).fill(1), 3);
        this.root.add(m);
        return m;
      }));
    }
  }

  setRail(id: string): void {
    const next = this.sections.get(id);
    if (!next || next === this.active) return;
    if (this.active) this.active.ribbons.visible = false;
    this.active = next;
    next.ribbons.visible = true;
    this.halos?.set(next.lamps);
    this.lastU = -1;
  }

  private readonly m = new Matrix4();
  private readonly quat = new Quaternion();
  private readonly paint = new Color();
  private readonly s = new Vector3();
  private readonly d = new Vector3();

  /** Collect the instances the camera can see. The rail always looks forward, so distance plus a half-space test is enough. */
  private cull(cam: PerspectiveCamera): void {
    const fwd = this.d.set(0, 0, -1).applyQuaternion(cam.quaternion), fx = fwd.x, fz = fwd.z, c = cam.position;
    for (const [name, meshes] of this.batches) {
      const list = this.active.kits.get(name), r = this.assets.kit(name).radius, cap = meshes[0]!.instanceMatrix.count;
      let n = 0;
      if (list) for (const k of list) {
        const x = k.pos.x - c.x, z = k.pos.z - c.z, reach = r * k.scale;
        const dist = Math.hypot(x, z);
        if (dist - reach > this.view || x * fx + z * fz < -reach - 3 || n >= cap) continue;
        let scale = k.scale;
        // Cover standing on the camera's own path folds away once the fight has moved on.
        if (k.temp) { const near = clamp01((dist - 5) / 3.5); if (near <= 0) continue; scale *= near; }
        this.quat.setFromAxisAngle(UP, k.yaw);
        this.m.compose(k.pos, this.quat, this.s.setScalar(scale));
        for (const mesh of meshes) { this.m.toArray(mesh.instanceMatrix.array, n * 16); if (mesh.instanceColor) mesh.setColorAt(n, this.paint.set(k.tint ?? '#ffffff')); }
        n++;
      }
      for (const mesh of meshes) { mesh.count = n; mesh.visible = n > 0; mesh.instanceMatrix.needsUpdate = true; if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true; }
    }
  }

  private readonly ranked: { l: LampSpot; d: number }[] = [];

  update(dt: number, cam: PerspectiveCamera, u: number): void {
    this.sky.position.copy(cam.position);
    const fwd = this.d.set(0, 0, -1).applyQuaternion(cam.quaternion);
    const fx = cam.position.x + fwd.x * 9, fz = cam.position.z + fwd.z * 9;
    this.sun.target.position.set(fx + fwd.x * 4, cam.position.y - 1.6, fz + fwd.z * 4);
    this.sun.position.copy(this.sun.target.position).addScaledVector(this.sunDir, 45);
    if (Math.abs(u - this.lastU) > 1e-5) { this.lastU = u; this.cull(cam); }

    const buzz = this.flicker > 0 ? 1 - this.flicker * (Math.sin(performance.now() * 0.021) * Math.sin(performance.now() * 0.0137) > 0.35 ? 0.85 : 0.1) : 1;
    U.lamp.value = damp(U.lamp.value, this.power * buzz, 14, dt);
    this.ranked.length = 0;
    for (const l of this.active.lamps) { const d = (l.pos.x - fx) ** 2 + (l.pos.z - fz) ** 2; if (d < 1400) this.ranked.push({ l, d }); }
    this.ranked.sort((a, b) => a.d - b.d);
    for (let i = 2; i < this.q.lights; i++) {
      const r = this.ranked[i - 2];
      if (!r) { lightColor[i]!.setScalar(0); continue; }
      const p = r.l.power, k = p * 0.07 * U.lamp.value;
      lightPos[i]!.set(r.l.pos.x, r.l.pos.y, r.l.pos.z, 8 + p * 0.6);
      lightColor[i]!.set(this.lampColor.r * k, this.lampColor.g * k, this.lampColor.b * k, 0);
    }
  }

  dispose(): void {
    this.scene.remove(this.root);
    this.scene.environment = null; this.scene.fog = null;
    (this.scene as unknown as { fogNode: Node }).fogNode = null;
    for (const list of this.batches.values()) for (const m of list) m.dispose();
    for (const o of this.owned) o.dispose();
    this.sky.geometry.dispose(); (this.sky.material as Material).dispose();
    this.halos.dispose();
    this.sun.dispose();
  }
}
