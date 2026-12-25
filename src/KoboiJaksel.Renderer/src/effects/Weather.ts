import { Color, type InstancedBufferGeometry, Mesh, NormalBlending, AdditiveBlending, type PerspectiveCamera, Vector3 } from 'three';
import { MeshBasicNodeMaterial } from 'three/webgpu';
import type { EnvironmentDef } from '../contracts';
import { U } from '../shaders/globals';
import { t, type Node } from '../shaders/tsl';
import { instancedQuads } from './Halos';

interface Spec { count: number; box: [number, number, number]; fall: number; drift: number; wobble: number; size: [number, number]; color: string[]; add: boolean; shape: 'streak' | 'disc' | 'flake' | 'square' | 'puff' | 'ring'; alpha: number; blink?: boolean; }
const SPECS: Record<string, Spec> = {
  rain: { count: 1500, box: [22, 14, 26], fall: 17, drift: 1.4, wobble: 0, size: [0.012, 0.75], color: ['#b8ccff'], add: true, shape: 'streak', alpha: 0.3 },
  snow: { count: 1000, box: [26, 14, 30], fall: 1.7, drift: 0.9, wobble: 0.8, size: [0.05, 0.05], color: ['#ffffff'], add: false, shape: 'disc', alpha: 0.85 },
  leaves: { count: 90, box: [26, 10, 30], fall: 0.9, drift: 0.8, wobble: 1.4, size: [0.09, 0.05], color: ['#7ea34a', '#c49a3a', '#8a5a2a'], add: false, shape: 'flake', alpha: 0.95 },
  fireflies: { count: 110, box: [28, 5, 32], fall: -0.05, drift: 0.2, wobble: 1.6, size: [0.09, 0.09], color: ['#d8ff6a', '#ffe08a'], add: true, shape: 'disc', alpha: 1.5, blink: true },
  embers: { count: 220, box: [26, 9, 30], fall: -0.8, drift: 0.5, wobble: 1, size: [0.045, 0.045], color: ['#ff8a2a', '#ffc04a'], add: true, shape: 'disc', alpha: 1.6, blink: true },
  dust: { count: 160, box: [22, 7, 26], fall: 0.05, drift: 0.25, wobble: 0.6, size: [0.035, 0.035], color: ['#ffe9c0'], add: true, shape: 'disc', alpha: 0.35 },
  mist: { count: 34, box: [44, 2.4, 44], fall: 0, drift: 0.5, wobble: 0.4, size: [11, 4.2], color: ['#cfe0dc'], add: false, shape: 'puff', alpha: 0.13 },
  confetti: { count: 260, box: [24, 11, 28], fall: 1.2, drift: 0.4, wobble: 1.2, size: [0.07, 0.045], color: ['#ff2e7e', '#ffc814', '#0e9f5b', '#3a8aff', '#ffffff'], add: false, shape: 'flake', alpha: 1 },
  bubbles: { count: 240, box: [24, 11, 28], fall: -1.1, drift: 0.2, wobble: 0.6, size: [0.09, 0.09], color: ['#bff6ff'], add: true, shape: 'ring', alpha: 0.6 },
  glitch: { count: 170, box: [26, 9, 30], fall: -0.5, drift: 0, wobble: 0.2, size: [0.08, 0.08], color: ['#54f0d8', '#ff4fa0', '#ffd23a'], add: true, shape: 'square', alpha: 0.9, blink: true },
};

/** Weather that costs the CPU nothing: positions are a function of instance index and time, wrapped around the camera. */
export class Weather {
  readonly mesh: Mesh | null = null;
  private readonly at = t.uniform(new Vector3());
  constructor(env: EnvironmentDef, amount: number) {
    const s = SPECS[env.weather];
    if (!s) return;
    const g: InstancedBufferGeometry = instancedQuads(Math.max(8, Math.round(s.count * (s.shape === 'puff' ? Math.min(1, amount) : amount))));
    const id = t.float(t.instanceIndex), h = (k: number): Node => t.hash(id.mul(3.17).add(k * 131.7)), box = t.vec3(...s.box);
    const base = t.vec3(h(1), h(2), h(3)).mul(box), sp = h(4).mul(0.6).add(0.7), time = t.time;
    const move = t.vec3(time.mul(s.drift).mul(sp).add(t.sin(time.mul(sp).add(h(5).mul(20))).mul(s.wobble)), time.mul(-s.fall).mul(sp), t.cos(time.mul(sp.mul(0.8)).add(h(6).mul(20))).mul(s.wobble));
    // Wrap around the camera so the volume follows the player without popping.
    const half = box.mul(0.5), rel = t.mod(base.add(move).sub(this.at), box).sub(half).add(t.vec3(0, s.shape === 'puff' ? -0.6 : s.box[1] * 0.18, 0)), p = rel.add(this.at);
    const q = t.positionGeometry.xy, w = s.size[0], l = s.size[1];
    let clip: Node;
    if (s.shape === 'streak') {
      const top = p.add(t.vec3(l * 0.08, l, 0)), a = t.cameraViewMatrix.mul(t.vec4(t.mix(p, top, q.y.add(0.5)), 1));
      clip = t.cameraProjectionMatrix.mul(a.add(t.vec4(q.x.mul(w), 0, 0, 0)));
    } else {
      const spin = s.shape === 'flake' ? time.mul(3).mul(sp).add(h(7).mul(9)) : t.float(0), flat = s.shape === 'flake' ? t.sin(spin.mul(1.7)) : t.float(1);
      const o = t.vec2(q.x.mul(w).mul(flat), q.y.mul(l)), cs = t.cos(spin), sn = t.sin(spin);
      clip = t.cameraProjectionMatrix.mul(t.cameraViewMatrix.mul(t.vec4(p, 1)).add(t.vec4(o.x.mul(cs).sub(o.y.mul(sn)), o.x.mul(sn).add(o.y.mul(cs)), 0, 0)));
    }
    const uv = t.uv().sub(0.5), d = t.length(uv).mul(2);
    const mask: Node = s.shape === 'streak' ? t.uv().y.mul(t.abs(uv.x).mul(2).oneMinus()) : s.shape === 'disc' ? t.pow(t.max(0, d.oneMinus()), 1.5) : s.shape === 'puff' ? t.pow(t.max(0, d.oneMinus()), 1.4)
      : s.shape === 'ring' ? t.smoothstep(0.2, 0, t.abs(d.sub(0.75))).add(t.smoothstep(0.3, 0, t.length(uv.sub(t.vec2(-0.15, 0.17))).mul(2))) : t.float(1);
    const edge = t.length(rel.xz.div(half.xz)), near = t.smoothstep(0.25, s.shape === 'puff' ? 7 : 1.6, t.length(p.sub(t.cameraPosition)));
    const blink = s.blink ? t.sin(time.mul(sp.mul(3)).add(h(8).mul(30))).mul(0.5).add(0.5) : t.float(1);
    const alpha = mask.mul(s.alpha).mul(t.varying(t.smoothstep(1.15, 0.7, edge).mul(near).mul(blink)));
    let col: Node = t.uniform(new Color(s.color[0]));
    s.color.slice(1).forEach((c, i) => { col = t.mix(col, t.uniform(new Color(c)), t.step((i + 1) / s.color.length, h(9))); });
    if (s.shape === 'puff') col = t.mix(U.fogColor, col, 0.3);
    if (s.shape === 'streak') col = t.mix(col, U.glow, 0.25);
    const m = new MeshBasicNodeMaterial({ transparent: true, depthWrite: false, blending: s.add ? AdditiveBlending : NormalBlending });
    m.fog = false; m.toneMapped = false;
    (m as { vertexNode: Node }).vertexNode = clip;
    (m as { colorNode: Node }).colorNode = s.add ? t.varying(col).mul(alpha) : t.varying(col).mul(s.shape === 'puff' ? 1 : U.lamp.mul(0.2).add(0.7));
    if (!s.add) (m as { opacityNode: Node }).opacityNode = t.clamp(alpha, 0, 1);
    this.mesh = new Mesh(g, m);
    this.mesh.frustumCulled = false; this.mesh.renderOrder = 5; this.mesh.name = 'weather';
  }
  update(cam: PerspectiveCamera): void { this.at.value.copy(cam.position); }
  dispose(): void { this.mesh?.geometry.dispose(); (this.mesh?.material as MeshBasicNodeMaterial | undefined)?.dispose(); }
}
