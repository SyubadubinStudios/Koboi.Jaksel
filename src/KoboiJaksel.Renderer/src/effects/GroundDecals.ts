import { DynamicDrawUsage, InstancedBufferAttribute, Mesh, NormalBlending, type Vector3 } from 'three';
import { MeshBasicNodeMaterial } from 'three/webgpu';
import { t, type Node } from '../shaders/tsl';
import { instancedQuads } from './Halos';

/** Soft contact blobs under characters, and bullet scorch marks. Flat quads on the ground, one draw call. */
export class GroundDecals {
  readonly mesh: Mesh;
  private readonly a: InstancedBufferAttribute;
  private readonly b: InstancedBufferAttribute;
  private blobs = 0;
  private next = 0;
  constructor(private readonly maxBlobs = 24, private readonly maxMarks = 40) {
    const g = instancedQuads(maxBlobs + maxMarks), n = maxBlobs + maxMarks;
    this.a = new InstancedBufferAttribute(new Float32Array(n * 4), 4); this.b = new InstancedBufferAttribute(new Float32Array(n * 2), 2);
    this.a.setUsage(DynamicDrawUsage); this.b.setUsage(DynamicDrawUsage);
    g.setAttribute('dA', this.a); g.setAttribute('dB', this.b);
    const A = t.attribute('dA', 'vec4'), B = t.varying(t.attribute('dB', 'vec2')), p = t.positionGeometry;
    const world = A.xyz.add(t.vec3(p.x.mul(A.w), 0, p.y.mul(A.w))), uv = t.uv().sub(0.5).mul(2), d = t.length(uv);
    const m = new MeshBasicNodeMaterial({ transparent: true, depthWrite: false, blending: NormalBlending, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
    m.fog = false;
    (m as { vertexNode: Node }).vertexNode = t.cameraProjectionMatrix.mul(t.cameraViewMatrix.mul(t.vec4(world, 1)));
    (m as { colorNode: Node }).colorNode = t.vec3(0.005, 0.005, 0.012);
    (m as { opacityNode: Node }).opacityNode = t.pow(t.max(0, d.oneMinus()), t.mix(1.2, 0.8, B.y)).mul(B.x);
    this.mesh = new Mesh(g, m);
    this.mesh.frustumCulled = false; this.mesh.renderOrder = 1;
  }
  begin(): void { this.blobs = 0; }
  blob(p: Vector3, y: number, size: number, strength = 0.62): void { if (this.blobs < this.maxBlobs) { this.a.setXYZW(this.blobs, p.x, y + 0.02, p.z, size); this.b.setXY(this.blobs++, strength, 0); } }
  mark(p: Vector3, size: number): void {
    const i = this.maxBlobs + (this.next++ % this.maxMarks);
    this.a.setXYZW(i, p.x, p.y + 0.015, p.z, size); this.b.setXY(i, 0.75, 1);
  }
  end(): void { for (let i = this.blobs; i < this.maxBlobs; i++) this.a.setW(i, 0); this.a.needsUpdate = true; this.b.needsUpdate = true; }
  dispose(): void { this.mesh.geometry.dispose(); (this.mesh.material as MeshBasicNodeMaterial).dispose(); }
}
