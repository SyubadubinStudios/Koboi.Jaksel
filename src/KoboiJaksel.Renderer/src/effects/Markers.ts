import { DynamicDrawUsage, InstancedBufferAttribute, type InstancedBufferGeometry, Mesh, type Vector3 } from 'three';
import { additive } from '../shaders/materials';
import { t } from '../shaders/tsl';
import { billboardVertex, instancedQuads } from './Halos';

/**
 * Billboards the player has to read instantly: the traffic-light telegraph around enemies about to shoot, and boss
 * weak points. Drawn over everything, so cover never hides a warning.
 */
export class Markers {
  readonly mesh: Mesh;
  private readonly a: InstancedBufferAttribute;
  private readonly b: InstancedBufferAttribute;
  private n = 0;
  constructor(private readonly max = 40) {
    const g = instancedQuads(0);
    this.a = new InstancedBufferAttribute(new Float32Array(max * 4), 4); this.b = new InstancedBufferAttribute(new Float32Array(max * 4), 4);
    this.a.setUsage(DynamicDrawUsage); this.b.setUsage(DynamicDrawUsage);
    g.setAttribute('mA', this.a); g.setAttribute('mB', this.b);
    // B = kind (0 telegraph, 1 weak point, 2 finisher), progress, strength
    const A = t.attribute('mA', 'vec4'), B = t.varying(t.attribute('mB', 'vec4')), uv = t.uv().sub(0.5).mul(2), d = t.length(uv), ang = t.atan(uv.x, uv.y).div(Math.PI * 2).add(0.5);
    const k = B.y, col = t.mix(t.mix(t.vec3(0.1, 1, 0.35), t.vec3(1, 0.8, 0.05), t.smoothstep(0.25, 0.55, k)), t.vec3(1, 0.08, 0.05), t.smoothstep(0.62, 0.85, k));
    const track = t.smoothstep(0.09, 0.03, t.abs(d.sub(0.8))), fill = track.mul(t.step(ang, k)), closing = t.smoothstep(0.05, 0.0, t.abs(d.sub(t.mix(1, 0.8, k))));
    const pulse = t.sin(t.time.mul(26)).mul(0.5).add(0.5).mul(t.smoothstep(0.75, 0.9, k));
    const tele = col.mul(fill.mul(1.5).add(track.mul(0.22)).add(closing.mul(0.6)).add(t.pow(t.max(0, d.oneMinus()), 2).mul(pulse).mul(0.9)));
    const beat = t.sin(t.time.mul(7)).mul(0.5).add(0.5), r1 = t.smoothstep(0.1, 0.02, t.abs(d.sub(t.mix(0.62, 0.8, beat)))), dot = t.smoothstep(0.3, 0.12, d), notch = t.step(0.12, t.min(t.abs(uv.x), t.abs(uv.y)));
    const weak = t.mix(t.vec3(1, 0.75, 0.15), t.vec3(1, 0.12, 0.5), k).mul(r1.mul(notch).add(dot.mul(0.7)));
    const fin = t.vec3(1, 0.9, 0.3).mul(r1.add(t.smoothstep(0.05, 0.01, t.abs(d.sub(t.mix(1, 0.25, k)))))).add(t.vec3(1, 0.1, 0.45).mul(dot));
    const out = t.select(B.x.lessThan(0.5), tele, t.select(B.x.lessThan(1.5), weak, fin)).mul(B.z);
    this.mesh = new Mesh(g, additive(out, { depthTest: false, vertex: billboardVertex(A.xyz, A.w) }));
    this.mesh.frustumCulled = false; this.mesh.renderOrder = 20;
  }
  begin(): void { this.n = 0; }
  add(at: Vector3, size: number, kind: 0 | 1 | 2, progress: number, strength = 1): void {
    if (this.n >= this.max) return;
    this.a.setXYZW(this.n, at.x, at.y, at.z, size); this.b.setXYZW(this.n, kind, progress, strength, 0); this.n++;
  }
  end(): void {
    (this.mesh.geometry as InstancedBufferGeometry).instanceCount = this.n;
    this.mesh.visible = this.n > 0;
    if (this.n) { this.a.needsUpdate = true; this.b.needsUpdate = true; }
  }
  dispose(): void { this.mesh.geometry.dispose(); (this.mesh.material as { dispose(): void }).dispose(); }
}
