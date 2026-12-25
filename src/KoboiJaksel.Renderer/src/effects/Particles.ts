import { AddEquation, Color, CustomBlending, DynamicDrawUsage, InstancedBufferAttribute, type InstancedBufferGeometry, Mesh, OneFactor, OneMinusSrcAlphaFactor, type Vector3 } from 'three';
import { MeshBasicNodeMaterial } from 'three/webgpu';
import { t, type Node } from '../shaders/tsl';
import { instancedQuads } from './Halos';

export interface Burst {
  at: Vector3; count: number; color: string | readonly string[]; speed?: number; spread?: number; up?: number; size?: number; grow?: number;
  life?: number; gravity?: number; drag?: number; /** 0 = smoke that covers, 1 = pure light. */ glow?: number; dir?: Vector3;
  /** 0 soft disc, 1 hard square (glitch, confetti), 2 streak along velocity, 3 ring. */ shape?: 0 | 1 | 2 | 3; spin?: number; jitter?: number; bright?: number;
}

const F = 16;
const cache = new Map<string, Color>();
const rgb = (hex: string): Color => { let c = cache.get(hex); if (!c) cache.set(hex, (c = new Color(hex))); return c; };

/**
 * One pool, one draw call. Particles are simulated on the CPU in a flat array; premultiplied blending lets smoke and
 * sparks share the same material.
 */
export class Particles {
  readonly mesh: Mesh;
  private readonly p: Float32Array;
  private readonly look: Uint8Array;
  private readonly a: InstancedBufferAttribute;
  private readonly b: InstancedBufferAttribute;
  private readonly c: InstancedBufferAttribute;
  private n = 0;

  constructor(readonly max: number) {
    this.p = new Float32Array(max * F);
    this.look = new Uint8Array(max);
    const g = instancedQuads(0);
    const attr = (name: string) => { const x = new InstancedBufferAttribute(new Float32Array(max * 4), 4); x.setUsage(DynamicDrawUsage); g.setAttribute(name, x); return x; };
    this.a = attr('pA'); this.b = attr('pB'); this.c = attr('pC');
    const A = t.attribute('pA', 'vec4'), B = t.attribute('pB', 'vec4'), C = t.attribute('pC', 'vec4');
    // C = shape, rotation, glow, stretch
    const cs = t.cos(C.y), sn = t.sin(C.y), q = t.positionGeometry.xy.mul(t.vec2(A.w, A.w.mul(C.w)));
    const off = t.vec2(q.x.mul(cs).sub(q.y.mul(sn)), q.x.mul(sn).add(q.y.mul(cs)));
    const m = new MeshBasicNodeMaterial({ transparent: true, depthWrite: false, blending: CustomBlending, blendEquation: AddEquation, blendSrc: OneFactor, blendDst: OneMinusSrcAlphaFactor });
    m.fog = false; m.toneMapped = false;
    (m as { vertexNode: Node }).vertexNode = t.cameraProjectionMatrix.mul(t.cameraViewMatrix.mul(t.vec4(A.xyz, 1)).add(t.vec4(off, 0, 0)));
    const uv = t.uv().sub(0.5), d = t.length(uv).mul(2), shape = t.varying(C.x), glow = t.varying(C.z), col = t.varying(B);
    const soft = t.pow(t.max(0, d.oneMinus()), 1.6), square = t.step(t.max(t.abs(uv.x), t.abs(uv.y)), 0.46), ring = t.smoothstep(0.16, 0, t.abs(d.sub(0.8)));
    const mask = t.select(shape.lessThan(0.5), soft, t.select(shape.lessThan(1.5), square, t.select(shape.lessThan(2.5), soft.mul(1.6), ring)));
    const alpha = mask.mul(col.a);
    (m as { outputNode: Node }).outputNode = t.vec4(col.rgb.mul(alpha), alpha.mul(glow.oneMinus()));
    this.mesh = new Mesh(g, m);
    this.mesh.frustumCulled = false; this.mesh.renderOrder = 6; this.mesh.name = 'particles';
  }

  emit(o: Burst): void {
    const list = typeof o.color === 'string' ? [o.color] : o.color, speed = o.speed ?? 3, spread = o.spread ?? 1, life = o.life ?? 0.7, bright = o.bright ?? 1;
    for (let k = 0; k < o.count; k++) {
      if (this.n >= this.max) return;
      const i = this.n++, x = i * F, p = this.p, c = rgb(list[(Math.random() * list.length) | 0]!);
      const th = Math.random() * Math.PI * 2, z = Math.random() * 2 - 1, r = Math.sqrt(1 - z * z), v = speed * (0.35 + Math.random() * 0.75), j = o.jitter ?? 0.06;
      p[x] = o.at.x + (Math.random() - 0.5) * j * 2; p[x + 1] = o.at.y + (Math.random() - 0.5) * j * 2; p[x + 2] = o.at.z + (Math.random() - 0.5) * j * 2;
      p[x + 3] = r * Math.cos(th) * v * spread + (o.dir?.x ?? 0) * v; p[x + 4] = z * v * spread + (o.dir?.y ?? 0) * v + (o.up ?? 0); p[x + 5] = r * Math.sin(th) * v * spread + (o.dir?.z ?? 0) * v;
      p[x + 6] = 0; p[x + 7] = life * (0.6 + Math.random() * 0.7);
      p[x + 8] = (o.size ?? 0.12) * (0.6 + Math.random() * 0.8); p[x + 9] = o.grow ?? 0;
      p[x + 10] = o.gravity ?? 6; p[x + 11] = o.drag ?? 1.5;
      p[x + 12] = (o.spin ?? 0) * (Math.random() - 0.5) * 2; p[x + 13] = c.r * bright; p[x + 14] = c.g * bright; p[x + 15] = c.b * bright;
      this.look[i] = (o.shape ?? 0) | (Math.round((o.glow ?? 1) * 15) << 4);
    }
  }

  update(dt: number, camRight: Vector3, camUp: Vector3): void {
    const p = this.p, A = this.a.array, B = this.b.array, C = this.c.array;
    for (let i = 0; i < this.n;) {
      const x = i * F, age = (p[x + 6]! += dt), life = p[x + 7]!;
      if (age >= life) {
        const last = --this.n;
        if (last !== i) { p.copyWithin(x, last * F, last * F + F); this.look[i] = this.look[last]!; }
        continue;
      }
      const drag = Math.exp(-p[x + 11]! * dt);
      const vx = (p[x + 3]! *= drag), vy = (p[x + 4] = p[x + 4]! * drag - p[x + 10]! * dt), vz = (p[x + 5]! *= drag);
      p[x]! += vx * dt; p[x + 1]! += vy * dt; p[x + 2]! += vz * dt;
      const k = age / life, o = i * 4, l = this.look[i]!, shape = l & 15, size = p[x + 8]! * (1 + p[x + 9]! * k);
      A[o] = p[x]!; A[o + 1] = p[x + 1]!; A[o + 2] = p[x + 2]!; A[o + 3] = size;
      B[o] = p[x + 13]!; B[o + 1] = p[x + 14]!; B[o + 2] = p[x + 15]!; B[o + 3] = Math.min(1, k * 12) * (1 - k) ** 1.3;
      C[o] = shape; C[o + 2] = (l >> 4) / 15; C[o + 3] = 1;
      if (shape === 2) {
        const sx = vx * camRight.x + vy * camRight.y + vz * camRight.z, sy = vx * camUp.x + vy * camUp.y + vz * camUp.z;
        C[o + 1] = Math.atan2(sy, sx) - Math.PI / 2; C[o + 3] = 1 + Math.min(9, Math.hypot(sx, sy) * 0.9);
      } else C[o + 1] = age * p[x + 12]!;
      i++;
    }
    (this.mesh.geometry as InstancedBufferGeometry).instanceCount = this.n;
    this.mesh.visible = this.n > 0;
    for (const at of [this.a, this.b, this.c]) { at.clearUpdateRanges(); at.addUpdateRange(0, this.n * 4); at.needsUpdate = true; }
  }
  clear(): void { this.n = 0; }
  dispose(): void { this.mesh.geometry.dispose(); (this.mesh.material as MeshBasicNodeMaterial).dispose(); }
}
