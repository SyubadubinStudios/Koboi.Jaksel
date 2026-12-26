import { AdditiveBlending, Color, DoubleSide, type Material, type Object3D } from 'three';
import { MeshBasicNodeMaterial, MeshLambertNodeMaterial, MeshStandardNodeMaterial } from 'three/webgpu';
import type { PbrSource } from '../engine/Assets';
import type { Quality } from '../engine/Quality';
import { U, lampLight, noise } from './globals';
import { t, type Node } from './tsl';

/** Per-object values read by the shared actor materials through `userData`. */
export interface ActorLook { flash: number; dissolve: number; opacity: number; holo: number; heat: number; ice: number; tint: Color; }
export const newLook = (): ActorLook => ({ flash: 0, dissolve: 0, opacity: 1, holo: 0, heat: 0, ice: 0, tint: new Color(1, 1, 1) });
const WHITE = new Color(1, 1, 1);
const look = (key: Exclude<keyof ActorLook, 'tint'>, fallback = 0): Node =>
  t.uniform(fallback).onObjectUpdate(({ object }: { object: Object3D }) => (object.userData['look'] as ActorLook | undefined)?.[key] ?? fallback);

const vc = (): Node => t.attribute('color', 'vec4');
/** Paint of an instanced prop. three multiplies it into the diffuse colour only, so lamp light has to ask for it. */
const paint = t.Fn((_: unknown, builder: { object?: { instanceColor?: unknown } }) => (builder.object?.instanceColor ? t.varyingProperty('vec3', 'vInstanceColor') : t.vec3(1)));
type Lit = MeshStandardNodeMaterial | MeshLambertNodeMaterial;

function lit(q: Quality, metal: boolean): Lit {
  if (!q.pbr) return new MeshLambertNodeMaterial();
  const m = new MeshStandardNodeMaterial();
  m.metalness = metal ? 0.82 : 0; m.roughness = metal ? 0.36 : 0.8; m.envMapIntensity = metal ? 1.15 : 0.55;
  return m;
}

/** Grime and wear from the shared noise texture, projected along two axes so no UVs are needed. */
const grime = (p: Node, scale: number): Node => noise(t.vec2(p.x.add(p.z.mul(0.71)), p.y.add(p.z.mul(0.33))).mul(scale));

/** Fine relief from the same texture: weave on cloth, pores on skin, brushing on metal. Only worth its cost with PBR. */
const relief = (p: Node, scale: number, depth: number): Node => {
  const uv = t.vec2(p.x.add(p.z.mul(0.71)), p.y.add(p.z.mul(0.33))).mul(scale), a = noise(uv), b = noise(uv.mul(3.7).add(0.37));
  return t.normalize(t.normalViewGeometry.add(t.vec3(a.r.sub(b.b), b.r.sub(a.b), 0).mul(depth)));
};

export type Slot = 'body' | 'metal' | 'glow' | 'window' | 'facade';

export class Materials {
  readonly world: Record<Slot, Material>;
  readonly actor: Record<Slot, Material>;
  readonly weapon: Record<Slot, Material>;
  private readonly all: Material[] = [];
  private readonly pbrCache = new Map<string, Material>();
  private readonly weaponFinish: Node;

  constructor(private readonly q: Quality) {
    this.world = { body: this.surface(false), metal: this.surface(true), glow: this.glow(), window: this.glass(), facade: this.facade() };
    const a = { body: this.actorSurface(false), metal: this.actorSurface(true), glow: this.actorGlow(), window: this.actorGlass() };
    this.actor = { ...a, facade: a.window };
    const finish = (this.weaponFinish = t.uniform(new Color('#fff')).onObjectUpdate(({ object }: { object: { userData: { finish?: Color } } }) => object.userData.finish ?? WHITE) as Node);
    const w = { body: this.surface(false, 9), metal: this.surface(true, 9, finish), glow: this.glow(), window: this.glass() };
    this.weapon = { ...w, facade: w.window };
  }

  forWorld(slot: Slot, pbr?: PbrSource): Material {
    if (!pbr) return this.world[slot];
    const key = `w:${slot}:${pbr.id}`;
    let m = this.pbrCache.get(key);
    if (!m) { m = this.buildPbrWorld(slot, pbr); this.pbrCache.set(key, m); }
    return m;
  }

  forWeapon(slot: Slot, pbr?: PbrSource): Material {
    if (!pbr) return this.weapon[slot];
    const key = `g:${slot}:${pbr.id}`;
    let m = this.pbrCache.get(key);
    if (!m) { m = this.buildPbrWeapon(slot, pbr); this.pbrCache.set(key, m); }
    return m;
  }

  forActor(slot: Slot, pbr?: PbrSource): Material {
    if (!pbr) return this.actor[slot];
    const key = `a:${slot}:${pbr.id}`;
    let m = this.pbrCache.get(key);
    if (!m) { m = this.buildPbrActor(slot, pbr); this.pbrCache.set(key, m); }
    return m;
  }

  private pbrLit(): Lit {
    if (!this.q.pbr && this.q.name !== 'medium') return new MeshLambertNodeMaterial();
    const m = new MeshStandardNodeMaterial();
    m.envMapIntensity = 1.1;
    return m;
  }

  private pbrBase(pbr: PbrSource): { albedo: Node; rough: Node; metal: Node; ao: Node | null; emit: Node | null } {
    let albedo: Node = pbr.map ? t.texture(pbr.map).rgb : t.vec3(1);
    if (pbr.color.r !== 1 || pbr.color.g !== 1 || pbr.color.b !== 1) albedo = albedo.mul(t.vec3(pbr.color.r, pbr.color.g, pbr.color.b));
    if (pbr.hasVertexColor) albedo = albedo.mul(vc().rgb);
    const rough: Node = pbr.roughnessMap ? t.texture(pbr.roughnessMap).g.mul(pbr.roughness) : t.float(pbr.roughness);
    const metal: Node = pbr.metalnessMap ? t.texture(pbr.metalnessMap).b.mul(pbr.metalness) : t.float(pbr.metalness);
    const ao: Node | null = pbr.aoMap ? t.texture(pbr.aoMap).r : null;
    const hasEmit = pbr.emissiveMap !== null || pbr.emissive.r > 0.001 || pbr.emissive.g > 0.001 || pbr.emissive.b > 0.001;
    const emit: Node | null = hasEmit
      ? (pbr.emissiveMap ? t.texture(pbr.emissiveMap).rgb : t.vec3(1)).mul(t.vec3(pbr.emissive.r, pbr.emissive.g, pbr.emissive.b)).mul(pbr.emissiveIntensity)
      : null;
    return { albedo, rough, metal, ao, emit };
  }

  private buildPbrWorld(slot: Slot, pbr: PbrSource): Material {
    const m = this.pbrLit(), { albedo, rough, metal, ao, emit } = this.pbrBase(pbr);
    const col = (slot === 'body' ? albedo.mul(paint()) : albedo).toVar();
    (m as { colorNode: Node }).colorNode = m instanceof MeshStandardNodeMaterial || !ao ? col : col.mul(t.mix(0.45, 1, ao));
    if (m instanceof MeshStandardNodeMaterial) {
      if (pbr.normalMap) (m as { normalNode: Node }).normalNode = t.normalMap(t.texture(pbr.normalMap), t.vec2(pbr.normalScale, pbr.normalScale));
      if (ao) (m as { aoNode: Node }).aoNode = ao;
      (m as { metalnessNode: Node }).metalnessNode = metal;
      (m as { roughnessNode: Node }).roughnessNode = t.clamp(rough.sub(U.wet.mul(t.max(0, t.normalWorld.y)).mul(0.42)), 0.06, 1);
      m.envMapIntensity = slot === 'window' ? 1.55 : 1.05;
    }
    let em: Node = col.mul(lampLight(this.q.lights, t.positionWorld, t.normalWorld)).mul(m instanceof MeshStandardNodeMaterial ? 0.65 : 1).add(this.rim(slot === 'metal' ? 0.25 : 0.12));
    if (emit) em = em.add(emit.mul(U.lamp.mul(0.82).add(0.12)));
    (m as { emissiveNode: Node }).emissiveNode = em;
    return this.keep(m, `pbr-world-${pbr.id}`);
  }

  private buildPbrWeapon(slot: Slot, pbr: PbrSource): Material {
    const m = this.pbrLit(), { albedo, rough, metal, ao, emit } = this.pbrBase(pbr);
    // Weapon finish tints metallic areas smoothly while preserving natural wood, leather, rubber and skin.
    const mask = slot === 'metal' ? t.float(0.9) : metal.mul(0.85);
    const col = t.mix(albedo, albedo.mul(this.weaponFinish), mask).toVar();
    (m as { colorNode: Node }).colorNode = m instanceof MeshStandardNodeMaterial || !ao ? col : col.mul(t.mix(0.5, 1, ao));
    if (m instanceof MeshStandardNodeMaterial) {
      if (pbr.normalMap) (m as { normalNode: Node }).normalNode = t.normalMap(t.texture(pbr.normalMap), t.vec2(pbr.normalScale, pbr.normalScale));
      if (ao) (m as { aoNode: Node }).aoNode = ao;
      (m as { metalnessNode: Node }).metalnessNode = metal;
      (m as { roughnessNode: Node }).roughnessNode = t.clamp(rough, 0.06, 1);
      m.envMapIntensity = 1.25;
    }
    let em: Node = col.mul(lampLight(this.q.lights, t.positionWorld, t.normalWorld)).add(this.rim(0.18));
    if (emit) em = em.add(emit.mul(1.15));
    (m as { emissiveNode: Node }).emissiveNode = em;
    return this.keep(m, `pbr-weapon-${pbr.id}`);
  }

  private buildPbrActor(slot: Slot, pbr: PbrSource): Material {
    const m = this.pbrLit(), { albedo, rough, metal, ao, emit } = this.pbrBase(pbr);
    const { edge, mask } = this.dissolve(m);
    const tint: Node = t.uniform(WHITE.clone()).onObjectUpdate(({ object }: { object: Object3D }) => (object.userData['look'] as ActorLook | undefined)?.tint ?? WHITE);
    const flash = look('flash'), holo = look('holo'), heat = look('heat'), ice = look('ice');
    const col = t.mix(albedo.mul(tint), t.vec3(0.62, 0.85, 1), ice.mul(0.75)).toVar();
    (m as { colorNode: Node }).colorNode = (m instanceof MeshStandardNodeMaterial || !ao ? col : col.mul(t.mix(0.45, 1, ao))).mul(holo.oneMinus());
    if (m instanceof MeshStandardNodeMaterial) {
      if (pbr.normalMap) (m as { normalNode: Node }).normalNode = t.normalMap(t.texture(pbr.normalMap), t.vec2(pbr.normalScale, pbr.normalScale));
      if (ao) (m as { aoNode: Node }).aoNode = ao;
      (m as { metalnessNode: Node }).metalnessNode = metal;
      (m as { roughnessNode: Node }).roughnessNode = t.clamp(rough.sub(ice.mul(0.5)), 0.08, 1);
      m.envMapIntensity = slot === 'metal' ? 1.25 : 0.95;
    }
    const scan = t.sin(t.positionWorld.y.mul(70).sub(t.time.mul(9))).mul(0.25).add(0.75);
    const lum = t.dot(col, t.vec3(0.3, 0.6, 0.1));
    let em: Node = col.mul(lampLight(this.q.lights, t.positionWorld, t.normalWorld)).mul(m instanceof MeshStandardNodeMaterial ? 0.55 : 1).mul(holo.oneMinus())
      .add(this.rim(0.38))
      .add(t.vec3(1, 0.95, 0.85).mul(flash.mul(0.28)))
      .add(t.vec3(1, 0.32, 0.06).mul(heat.mul(0.55)))
      .add(t.vec3(0.15, 0.75, 1).mul(lum.mul(1.3).add(0.12)).mul(scan).mul(holo))
      .add(edge);
    if (emit) em = em.add(emit.mul(1.15).mul(holo.oneMinus()));
    (m as { emissiveNode: Node }).emissiveNode = em;
    this.finish(m, mask);
    return this.keep(m, `pbr-actor-${pbr.id}`);
  }

  private keep<T extends Material>(m: T, name: string): T { m.name = name; this.all.push(m); return m; }
  dispose(): void { for (const m of this.all) m.dispose(); this.pbrCache.clear(); }

  private rim(strength: Node | number): Node {
    // The smooth normal: relief would make the bright edge look furry.
    const f = t.pow(t.clamp(t.dot(t.normalViewGeometry, t.positionViewDirection), 0, 1).oneMinus(), 3);
    return U.rim.mul(f).mul(U.rimPower).mul(strength);
  }

  /** Stand-in for image-based lighting on presets without PBR: mirrored sky gradient plus a lamp-lit band. */
  private sheen(c: Node, metal: boolean): Node {
    if (this.q.pbr) return t.vec3(0);
    const r = t.reflect(t.normalize(t.positionWorld.sub(t.cameraPosition)), t.normalWorld), up = t.clamp(r.y.mul(0.5).add(0.5), 0, 1);
    const sky = t.mix(U.fogColor.mul(0.5), t.mix(U.horizon, U.top, t.smoothstep(0.6, 1, up)), t.smoothstep(0.42, 0.62, up)), lamp = U.glow.mul(t.smoothstep(0.1, 0.02, t.abs(r.y.sub(0.28)))).mul(U.lamp);
    return metal ? sky.add(lamp.mul(0.8)).mul(c.rgb).mul(0.95) : sky.add(lamp.mul(0.7)).mul(t.smoothstep(0.35, 1, c.a)).mul(0.16);
  }

  private surface(metal: boolean, detail = 0.35, finish?: Node): Lit {
    const m = lit(this.q, metal), c = vc(), g = grime(t.positionWorld, detail);
    const albedo = (finish ? c.rgb.mul(finish) : c.rgb).mul(g.r.mul(0.5).add(0.72)).mul(metal && !this.q.pbr ? 0.42 : 0.88).toVar();
    (m as { colorNode: Node }).colorNode = albedo;
    if (m instanceof MeshStandardNodeMaterial) {
      const base = metal ? t.float(0.36) : c.a.mul(-0.6).add(0.98);
      (m as { normalNode: Node }).normalNode = relief(t.positionWorld, detail * (metal ? 1.6 : 2.4), metal ? 0.07 : 0.16);
      (m as { roughnessNode: Node }).roughnessNode = t.clamp(base.add(g.b.sub(0.5).mul(0.22)).sub(U.wet.mul(t.max(0, t.normalWorld.y)).mul(0.45)), 0.08, 1);
    }
    (m as { emissiveNode: Node }).emissiveNode = albedo.mul(paint()).mul(lampLight(this.q.lights, t.positionWorld, t.normalWorld)).add(this.rim(metal ? 0.45 : 0.22)).add(this.sheen(c, metal));
    return this.keep(m, metal ? 'world-metal' : 'world-body');
  }

  private glow(): MeshBasicNodeMaterial {
    const m = new MeshBasicNodeMaterial();
    (m as { colorNode: Node }).colorNode = vc().rgb.mul(U.lamp.mul(1.75).add(0.12));
    return this.keep(m, 'glow');
  }

  private glass(): Lit {
    const m = lit(this.q, true), c = vc();
    const f = t.pow(t.clamp(t.dot(t.normalView, t.positionViewDirection), 0, 1).oneMinus(), 2);
    (m as { colorNode: Node }).colorNode = c.rgb.mul(0.45);
    (m as { emissiveNode: Node }).emissiveNode = c.rgb.mul(U.lamp.mul(0.35)).add(U.horizon.mul(f).mul(0.6));
    if (m instanceof MeshStandardNodeMaterial) m.roughness = 0.12;
    return this.keep(m, 'glass');
  }

  /** Office tower: procedural floors and windows, each lit or dark by hash, so one box reads as a building. */
  private facade(): Lit {
    const m = lit(this.q, true), c = vc(), p = t.positionGeometry, n = t.normalGeometry;
    const side = t.step(0.5, t.abs(n.x));
    const u = t.mix(p.x, p.z, side).mul(0.62), v = p.y.mul(0.36);
    const cell = t.floor(t.vec2(u, v)), f = t.fract(t.vec2(u, v));
    const seed = t.hash(cell.x.add(cell.y.mul(57)).add(side.mul(911)).add(t.floor(t.positionWorld.x.mul(0.01)).mul(13)));
    const pane = t.step(0.12, f.x).mul(t.step(f.x, 0.88)).mul(t.step(0.22, f.y)).mul(t.step(f.y, 0.86));
    const wall = t.step(0.5, t.abs(n.y)).oneMinus();
    const on = t.step(0.6, seed).mul(pane).mul(wall);
    const warm = t.mix(t.vec3(1, 0.72, 0.38), t.vec3(0.5, 0.8, 1), t.step(0.88, seed));
    (m as { colorNode: Node }).colorNode = t.mix(c.rgb, t.vec3(0.03, 0.05, 0.09), pane.mul(wall).mul(0.8));
    (m as { emissiveNode: Node }).emissiveNode = warm.mul(on).mul(t.fract(seed.mul(17)).mul(0.9).add(0.35)).mul(U.lamp).add(this.rim(0.2));
    if (m instanceof MeshStandardNodeMaterial) { m.metalness = 0.55; (m as { roughnessNode: Node }).roughnessNode = t.mix(0.7, 0.16, pane); }
    return this.keep(m, 'facade');
  }

  // ------------------------------------------------------------------ actors
  /** De-glitch: slices slide sideways and voxels switch off, with a cyan and magenta edge. No gore, by design. */
  private dissolve(m: Material): { edge: Node; mask: Node } {
    const d = look('dissolve'), o = look('opacity', 1), p = t.positionGeometry;
    const slice = t.hash(t.floor(p.y.mul(13)).add(3)).sub(0.5);
    (m as unknown as { positionNode: Node }).positionNode = t.positionLocal.add(t.vec3(slice.mul(d.add(U.glitch.mul(0.12))).mul(0.55), d.mul(d).mul(0.35), 0));
    const q = t.floor(p.mul(15)), h = t.hash(q.x.add(q.y.mul(31)).add(q.z.mul(73)).add(500));
    const edge = t.smoothstep(d.sub(0.02), d.add(0.16), h).oneMinus().mul(t.step(0.001, d));
    const dither = t.interleavedGradientNoise(t.screenCoordinate.xy);
    const mask = t.step(d, h.add(0.0005)).mul(t.step(dither, o.mul(1.02)));
    return { edge: t.mix(t.vec3(0.1, 1, 0.9), t.vec3(1, 0.15, 0.6), t.step(0.5, t.hash(q.y.add(q.x)))).mul(edge).mul(2.4), mask };
  }

  private finish(m: Material & { alphaTest: number }, mask: Node): void { (m as unknown as { opacityNode: Node }).opacityNode = mask; m.alphaTest = 0.5; }

  private actorSurface(metal: boolean): Lit {
    const m = lit(this.q, metal), c = vc(), { edge, mask } = this.dissolve(m);
    const tint: Node = t.uniform(WHITE.clone()).onObjectUpdate(({ object }: { object: Object3D }) => (object.userData['look'] as ActorLook | undefined)?.tint ?? WHITE);
    const flash = look('flash'), holo = look('holo'), heat = look('heat'), ice = look('ice');
    const wear = grime(t.positionGeometry, 1.3);
    const albedo = t.mix(c.rgb.mul(tint).mul(wear.r.mul(0.34).add(0.83)), t.vec3(0.62, 0.85, 1), ice.mul(0.75)).toVar();
    (m as { colorNode: Node }).colorNode = albedo.mul(holo.oneMinus());
    if (m instanceof MeshStandardNodeMaterial) {
      (m as { normalNode: Node }).normalNode = relief(t.positionGeometry, metal ? 3 : 5, metal ? 0.05 : 0.1);
      (m as { roughnessNode: Node }).roughnessNode = metal ? t.clamp(wear.b.mul(0.24).add(0.24), 0.1, 1) : t.clamp(c.a.mul(-0.6).add(0.94).add(wear.b.mul(0.12)).sub(ice.mul(0.5)), 0.1, 1);
    }
    const scan = t.sin(t.positionWorld.y.mul(70).sub(t.time.mul(9))).mul(0.25).add(0.75);
    const lum = t.dot(c.rgb, t.vec3(0.3, 0.6, 0.1));
    (m as { emissiveNode: Node }).emissiveNode = albedo.mul(lampLight(this.q.lights, t.positionWorld, t.normalWorld)).mul(holo.oneMinus())
      .add(this.rim(1.5)).add(this.sheen(c, metal).mul(holo.oneMinus())).add(t.vec3(1, 0.95, 0.85).mul(flash.mul(0.85))).add(t.vec3(1, 0.32, 0.06).mul(heat.mul(0.7)))
      .add(t.vec3(0.15, 0.75, 1).mul(lum.mul(1.3).add(0.12)).mul(scan).mul(holo)).add(edge);
    this.finish(m, mask);
    return this.keep(m, metal ? 'actor-metal' : 'actor-body');
  }

  private actorGlow(): MeshBasicNodeMaterial {
    const m = new MeshBasicNodeMaterial(), { edge, mask } = this.dissolve(m);
    (m as { colorNode: Node }).colorNode = vc().rgb.mul(1.9).add(edge).add(look('flash').mul(0.6));
    this.finish(m, mask);
    return this.keep(m, 'actor-glow');
  }

  private actorGlass(): MeshBasicNodeMaterial {
    const m = new MeshBasicNodeMaterial(), { edge, mask } = this.dissolve(m);
    const f = t.pow(t.clamp(t.dot(t.normalView, t.positionViewDirection), 0, 1).oneMinus(), 2);
    (m as { colorNode: Node }).colorNode = vc().rgb.mul(f.mul(1.4).add(0.35)).add(edge);
    this.finish(m, mask);
    return this.keep(m, 'actor-glass');
  }
}

/** Unlit additive material for beams, rings and flashes. `color` must return rgb already multiplied by its alpha. */
export function additive(color: Node, opts: { depthTest?: boolean; vertex?: Node } = {}): MeshBasicNodeMaterial {
  const m = new MeshBasicNodeMaterial({ transparent: true, depthWrite: false, depthTest: opts.depthTest ?? true, blending: AdditiveBlending, side: DoubleSide });
  m.fog = false; m.toneMapped = false;
  (m as { colorNode: Node }).colorNode = color;
  if (opts.vertex) (m as { vertexNode: Node }).vertexNode = opts.vertex;
  return m;
}
