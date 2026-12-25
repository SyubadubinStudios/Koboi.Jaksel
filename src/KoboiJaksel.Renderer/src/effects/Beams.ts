import { Color, DynamicDrawUsage, InstancedBufferAttribute, type InstancedBufferGeometry, Mesh, type Vector3 } from 'three';
import { additive } from '../shaders/materials';
import { t } from '../shaders/tsl';
import { instancedQuads } from './Halos';

interface Beam { from: Vector3; to: Vector3; color: Color; width: number; age: number; life: number; jag: number; }

/** Camera-facing ribbons between two points: tracers, lightning, boss lasers. */
export class Beams {
  readonly mesh: Mesh;
  private readonly list: Beam[] = [];
  private readonly at: InstancedBufferAttribute[];
  constructor(private readonly max = 72) {
    const g = instancedQuads(0);
    this.at = ['bA', 'bB', 'bC'].map((n) => { const a = new InstancedBufferAttribute(new Float32Array(max * 4), 4); a.setUsage(DynamicDrawUsage); g.setAttribute(n, a); return a; });
    const A = t.attribute('bA', 'vec4'), B = t.attribute('bB', 'vec4'), C = t.attribute('bC', 'vec4');
    const p = t.positionGeometry, a = t.cameraViewMatrix.mul(t.vec4(A.xyz, 1)).xyz, b = t.cameraViewMatrix.mul(t.vec4(B.xyz, 1)).xyz;
    const c = t.mix(a, b, p.y.add(0.5)), side = t.normalize(t.cross(b.sub(a), c.negate())), clip = t.cameraProjectionMatrix.mul(t.vec4(c.add(side.mul(p.x.mul(A.w))), 1));
    const x = t.abs(t.uv().x.sub(0.5)).mul(2), core = t.pow(t.max(0, x.oneMinus()), 2.2), col = t.varying(C);
    this.mesh = new Mesh(g, additive(t.mix(col.rgb, t.vec3(1), t.pow(core, 5).mul(0.7)).mul(core).mul(col.a), { vertex: clip }));
    this.mesh.frustumCulled = false; this.mesh.renderOrder = 7;
  }
  add(from: Vector3, to: Vector3, color: string, width = 0.05, life = 0.09, jag = 0): void {
    const parts = jag > 0 ? Math.min(9, 3 + Math.floor(from.distanceTo(to) / 1.4)) : 1;
    let a = from.clone();
    for (let i = 1; i <= parts && this.list.length < this.max; i++) {
      const b = from.clone().lerp(to, i / parts);
      if (jag > 0 && i < parts) { b.x += (Math.random() - 0.5) * jag; b.y += (Math.random() - 0.5) * jag; b.z += (Math.random() - 0.5) * jag; }
      this.list.push({ from: a, to: b, color: new Color(color), width, age: 0, life, jag });
      a = b;
    }
  }
  update(dt: number): void {
    let n = 0;
    for (let i = this.list.length - 1; i >= 0; i--) if ((this.list[i]!.age += dt) > this.list[i]!.life) this.list.splice(i, 1);
    for (const b of this.list) {
      const k = 1 - b.age / b.life;
      this.at[0]!.setXYZW(n, b.from.x, b.from.y, b.from.z, b.width * (0.5 + 0.5 * k)); this.at[1]!.setXYZW(n, b.to.x, b.to.y, b.to.z, 0);
      this.at[2]!.setXYZW(n, b.color.r, b.color.g, b.color.b, k * 2.4); n++;
    }
    (this.mesh.geometry as InstancedBufferGeometry).instanceCount = n;
    this.mesh.visible = n > 0;
    if (n) for (const a of this.at) a.needsUpdate = true;
  }
  dispose(): void { this.mesh.geometry.dispose(); (this.mesh.material as { dispose(): void }).dispose(); }
}
