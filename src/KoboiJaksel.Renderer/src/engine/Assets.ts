import { type AnimationClip, Box3, type BufferGeometry, Color, type KeyframeTrack, Mesh, MeshStandardMaterial, type Object3D, SkinnedMesh, type Texture, Vector3 } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { clone as cloneSkeleton } from 'three/addons/utils/SkeletonUtils.js';
import type { Slot } from '../shaders/materials';

/** Extracted PBR textures & factors from a textured GLB material. Undefined for legacy vertex-color meshes. */
export interface PbrSource {
  id: number;
  map: Texture | null;
  normalMap: Texture | null;
  roughnessMap: Texture | null;
  metalnessMap: Texture | null;
  aoMap: Texture | null;
  emissiveMap: Texture | null;
  color: Color;
  emissive: Color;
  emissiveIntensity: number;
  roughness: number;
  metalness: number;
  normalScale: number;
  hasVertexColor: boolean;
}

export interface KitPart { geometry: BufferGeometry; slot: Slot; pbr?: PbrSource; }
export interface Kit { parts: KitPart[]; box: Box3; radius: number; height: number; }
const FACADES = new Set(['tower_a', 'tower_b']);
let nextPbrId = 1;
const pbrIds = new WeakMap<object, number>();

function extractPbr(m: Mesh): PbrSource | undefined {
  const mat = Array.isArray(m.material) ? m.material[0] : m.material;
  if (!(mat instanceof MeshStandardMaterial)) return undefined;
  if (!mat.map && !mat.normalMap && !mat.roughnessMap && !mat.metalnessMap && !mat.emissiveMap) return undefined;
  let id = pbrIds.get(mat);
  if (!id) { id = nextPbrId++; pbrIds.set(mat, id); }
  return {
    id,
    map: mat.map ?? null,
    normalMap: mat.normalMap ?? null,
    roughnessMap: mat.roughnessMap ?? null,
    metalnessMap: mat.metalnessMap ?? null,
    aoMap: mat.aoMap ?? null,
    emissiveMap: mat.emissiveMap ?? null,
    color: mat.color.clone(),
    emissive: mat.emissive.clone(),
    emissiveIntensity: mat.emissiveIntensity ?? 1,
    roughness: mat.roughness,
    metalness: mat.metalness,
    normalScale: mat.normalScale ? mat.normalScale.x : 1,
    hasVertexColor: !!m.geometry.getAttribute('color'),
  };
}

const slotOf = (m: Mesh, kit = '', hasPbr = false): Slot => {
  const name = (Array.isArray(m.material) ? m.material[0]! : m.material).name;
  const s = (['metal', 'glow', 'window'] as const).find((k) => name.startsWith(k)) ?? 'body';
  return !hasPbr && s === 'window' && FACADES.has(kit) ? 'facade' : s;
};

/** Loads and caches GLB files. Materials in the files only name a slot; the game supplies its own shaders. */
export class Assets {
  readonly kits = new Map<string, Kit>();
  private readonly models = new Map<string, Promise<Object3D>>();
  private readonly loader = new GLTFLoader();
  private humanoid: AnimationClip[] = [];
  private quad: AnimationClip[] = [];
  private readonly restHips = { humanoid: 0.95, quad: 0.66 };
  private readonly clips = new Map<string, Map<string, AnimationClip>>();
  private base_: Promise<void> | null = null;

  constructor(readonly base: string) {}

  /** Files every mission needs. Safe to call repeatedly. */
  load(progress?: (done: number, total: number) => void): Promise<void> {
    return (this.base_ ??= (async () => {
      let done = 0;
      const step = async <T>(p: Promise<T>): Promise<T> => { const r = await p; progress?.(++done, 5); return r; };
      const file = (f: string) => this.loader.loadAsync(`${this.base}/models/${f}.glb`);
      const [kits, weapons, items, h, q] = await Promise.all([step(file('kits')), step(file('weapons')), step(file('items')), step(file('anims_humanoid')), step(file('anims_quad'))]);
      for (const g of [kits, weapons, items]) for (const o of g.scene.children) this.addKit(o);
      this.humanoid = h.animations; this.quad = q.animations;
      this.restHips.humanoid = h.scene.getObjectByName('hips')?.position.y ?? 0.95;
      this.restHips.quad = q.scene.getObjectByName('hips')?.position.y ?? 0.66;
    })());
  }

  private addKit(o: Object3D): void {
    const parts: KitPart[] = [], box = new Box3();
    o.updateWorldMatrix(true, true);
    o.traverse((c) => {
      if (!(c instanceof Mesh)) return;
      const geometry = c.geometry as BufferGeometry;
      if (!geometry.boundingBox) geometry.computeBoundingBox();
      box.union(geometry.boundingBox!);
      const pbr = extractPbr(c);
      parts.push({ geometry, slot: slotOf(c, o.name, !!pbr), pbr });
    });
    const s = box.getSize(new Vector3());
    this.kits.set(o.name, { parts, box, radius: Math.hypot(s.x, s.z) / 2, height: box.max.y });
  }

  kit(name: string): Kit {
    const k = this.kits.get(name);
    if (!k) throw new Error(`Kit "${name}" is missing from kits.glb, weapons.glb and items.glb`);
    return k;
  }

  /** Rigged model from enemies/ or bosses/. Each call returns an independent clone. */
  async model(name: string): Promise<Object3D> {
    let p = this.models.get(name);
    if (!p) {
      const dir = name.startsWith('boss_') ? 'bosses' : 'enemies';
      p = this.loader.loadAsync(`${this.base}/models/${dir}/${name}.glb`).then((g) => g.scene);
      this.models.set(name, p);
    }
    return cloneSkeleton(await p);
  }

  /**
   * Clips retargeted to a model. All rigs share bone names, so rotations copy over; only root and hips move, and
   * their offsets are scaled to the model's size.
   */
  clipsFor(name: string, model: Object3D, rig: 'humanoid' | 'quad'): Map<string, AnimationClip> {
    const cached = this.clips.get(name);
    if (cached) return cached;
    const k = (model.getObjectByName('hips')?.position.y ?? 0.95) / this.restHips[rig];
    const out = new Map<string, AnimationClip>();
    for (const c of rig === 'quad' ? this.quad : this.humanoid) {
      const clip = c.clone();
      clip.tracks = clip.tracks.filter((x: KeyframeTrack) => {
        const [bone, path] = x.name.split('.');
        return path === 'quaternion' ? !!model.getObjectByName(bone!) : path === 'position' && (bone === 'hips' || bone === 'root');
      });
      for (const x of clip.tracks) if (x.name.endsWith('.position')) x.values = x.values.map((v: number) => v * k) as typeof x.values;
      out.set(c.name, clip);
    }
    this.clips.set(name, out);
    return out;
  }

  static skins(o: Object3D): { mesh: Mesh; slot: Slot; pbr?: PbrSource }[] {
    const list: { mesh: Mesh; slot: Slot; pbr?: PbrSource }[] = [];
    o.traverse((c) => {
      if (c instanceof Mesh && (c instanceof SkinnedMesh || c.geometry)) {
        const pbr = extractPbr(c);
        list.push({ mesh: c, slot: slotOf(c, '', !!pbr), pbr });
      }
    });
    return list;
  }
}
