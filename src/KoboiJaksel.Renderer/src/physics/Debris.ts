import type RAPIER from '@dimforge/rapier3d-compat';
import { BoxGeometry, BufferAttribute, DynamicDrawUsage, InstancedMesh, type Material, Matrix4, Quaternion, Vector3, Color, InstancedBufferAttribute } from 'three';

interface Chunk { body: RAPIER.RigidBody; life: number; size: Vector3; color: Color; }
type Api = typeof RAPIER;
let api: Promise<Api> | null = null;
/** Rapier is Rust compiled to WebAssembly. It is a separate chunk, so low-end presets never download it. */
const load = (): Promise<Api> => (api ??= import('@dimforge/rapier3d-compat').then(async (m) => { await m.default.init(); return m.default; }));

/** Cosmetic rigid bodies: crate boards, sparks of machinery, dropped weapons, shell casings. Never affects gameplay. */
export class Debris {
  readonly mesh: InstancedMesh;
  private world: RAPIER.World | null = null;
  private lib: Api | null = null;
  private ground: RAPIER.RigidBody | null = null;
  private readonly chunks: Chunk[] = [];
  private acc = 0;
  private readonly m = new Matrix4(); private readonly q = new Quaternion(); private readonly p = new Vector3(); private readonly s = new Vector3();

  constructor(private readonly max: number, material: Material) {
    const g = new BoxGeometry(1, 1, 1);
    g.setAttribute('color', new BufferAttribute(new Float32Array(g.getAttribute('position').count * 4).fill(1), 4));
    this.mesh = new InstancedMesh(g, material, Math.max(1, max));
    this.mesh.instanceMatrix.setUsage(DynamicDrawUsage);
    this.mesh.instanceColor = new InstancedBufferAttribute(new Float32Array(Math.max(1, max) * 3).fill(1), 3);
    this.mesh.count = 0; this.mesh.frustumCulled = false; this.mesh.name = 'debris';
  }

  async init(groundY: number): Promise<void> {
    if (!this.max) return;
    this.lib = await load();
    this.world = new this.lib.World({ x: 0, y: -14, z: 0 });
    this.ground = this.world.createRigidBody(this.lib.RigidBodyDesc.fixed().setTranslation(0, groundY - 0.5, 0));
    this.world.createCollider(this.lib.ColliderDesc.cuboid(4000, 0.5, 4000).setRestitution(0.35).setFriction(0.8), this.ground);
  }
  setGround(y: number): void { this.ground?.setTranslation({ x: 0, y: y - 0.5, z: 0 }, false); }

  burst(at: Vector3, count: number, colors: readonly string[], size: number, force: number, dir?: Vector3): void {
    if (!this.world || !this.lib) return;
    for (let i = 0; i < count; i++) {
      if (this.chunks.length >= this.max) this.world.removeRigidBody(this.chunks.shift()!.body);
      const s = new Vector3(size * (0.4 + Math.random()), size * (0.3 + Math.random() * 0.5), size * (0.4 + Math.random()));
      const r = () => (Math.random() - 0.5) * 2;
      const body = this.world.createRigidBody(this.lib.RigidBodyDesc.dynamic().setTranslation(at.x + r() * 0.25, at.y + r() * 0.2, at.z + r() * 0.25)
        .setLinvel(r() * force + (dir?.x ?? 0) * force, Math.random() * force * 1.1 + 1, r() * force + (dir?.z ?? 0) * force).setAngvel({ x: r() * 12, y: r() * 12, z: r() * 12 }).setAngularDamping(0.6));
      this.world.createCollider(this.lib.ColliderDesc.cuboid(s.x / 2, s.y / 2, s.z / 2).setRestitution(0.3).setDensity(0.6), body);
      this.chunks.push({ body, life: 3.5 + Math.random() * 1.5, size: s, color: new Color(colors[(Math.random() * colors.length) | 0]) });
    }
  }

  update(dt: number): void {
    if (!this.world) return;
    if (this.chunks.length) {
      this.acc = Math.min(this.acc + dt, 0.05);
      while (this.acc >= 1 / 60) { this.world.step(); this.acc -= 1 / 60; }
    }
    let n = 0;
    for (let i = 0; i < this.chunks.length;) {
      const c = this.chunks[i]!;
      c.life -= dt;
      if (c.life <= 0) { this.world.removeRigidBody(c.body); this.chunks.splice(i, 1); continue; }
      const t = c.body.translation(), r = c.body.rotation(), k = Math.min(1, c.life * 2);
      this.m.compose(this.p.set(t.x, t.y, t.z), this.q.set(r.x, r.y, r.z, r.w), this.s.copy(c.size).multiplyScalar(k));
      this.mesh.setMatrixAt(n, this.m);
      this.mesh.instanceColor!.setXYZ(n++, c.color.r, c.color.g, c.color.b);
      i++;
    }
    this.mesh.count = n; this.mesh.visible = n > 0;
    this.mesh.instanceMatrix.needsUpdate = true; this.mesh.instanceColor!.needsUpdate = true;
  }
  dispose(): void { this.world?.free(); this.world = null; this.mesh.geometry.dispose(); this.mesh.dispose(); }
}
