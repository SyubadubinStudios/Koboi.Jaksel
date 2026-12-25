import { Color, InstancedBufferAttribute, InstancedBufferGeometry, Mesh, PlaneGeometry } from 'three';
import type { LampSpot } from '../scenes/placement';
import { U } from '../shaders/globals';
import { additive } from '../shaders/materials';
import { t, type Node } from '../shaders/tsl';

/** Quad expanded in view space around a per-instance centre: the base of every billboard in the game. */
export function billboardVertex(center: Node, size: Node): Node {
  const view = t.cameraViewMatrix.mul(t.vec4(center, 1));
  return t.cameraProjectionMatrix.mul(view.add(t.vec4(t.positionGeometry.xy.mul(size), 0, 0)));
}
export function instancedQuads(count: number): InstancedBufferGeometry {
  const g = new InstancedBufferGeometry(), q = new PlaneGeometry(1, 1);
  g.setIndex(q.index); g.setAttribute('position', q.getAttribute('position')); g.setAttribute('uv', q.getAttribute('uv')); g.setAttribute('normal', q.getAttribute('normal'));
  g.instanceCount = count;
  return g;
}

/** Soft glow around every lamp. */
export class Halos {
  readonly mesh: Mesh;
  private readonly at: InstancedBufferAttribute;
  constructor(max: number, color: string, power: number) {
    const g = instancedQuads(0);
    this.at = new InstancedBufferAttribute(new Float32Array(Math.max(1, max) * 3), 3);
    g.setAttribute('lampAt', this.at);
    const d = t.length(t.uv().sub(0.5)).mul(2), core = t.pow(t.max(0, d.oneMinus()), 3.2);
    const center = t.attribute('lampAt', 'vec3');
    const fade = t.varying(t.smoothstep(U.fogNear.add(10), U.fogFar.mul(1.2), t.length(center.sub(t.cameraPosition))).oneMinus());
    const m = additive(t.uniform(new Color(color)).mul(core).mul(0.6).mul(U.lamp).mul(fade), { vertex: billboardVertex(center, t.float(1.1 + power * 0.085)) });
    this.mesh = new Mesh(g, m);
    this.mesh.frustumCulled = false; this.mesh.renderOrder = 3; this.mesh.name = 'halos';
  }
  set(lamps: LampSpot[]): void {
    lamps.forEach((l, i) => this.at.setXYZ(i, l.pos.x, l.pos.y, l.pos.z));
    this.at.needsUpdate = true;
    (this.mesh.geometry as InstancedBufferGeometry).instanceCount = lamps.length;
  }
  dispose(): void { this.mesh.geometry.dispose(); (this.mesh.material as { dispose(): void }).dispose(); }
}
