import { ACESFilmicToneMapping, Color, type PerspectiveCamera, type Scene, SRGBColorSpace } from 'three';
import { bloom } from 'three/addons/tsl/display/BloomNode.js';
import { fxaa } from 'three/addons/tsl/display/FXAANode.js';
import { ao } from 'three/addons/tsl/display/GTAONode.js';
import { RenderPipeline, type WebGPURenderer } from 'three/webgpu';
import type { EnvironmentDef } from '../contracts';
import type { Quality } from '../engine/Quality';
import { t, type Node } from './tsl';

const luminance = (hex: string): number => { const c = new Color(hex); return c.r * 0.2126 + c.g * 0.7152 + c.b * 0.0722; };
/** Camera exposure for a level, from how bright its light, ground and haze are. Keeps snow and malls off the clipping point. */
export function exposureFor(env: EnvironmentDef): number {
  const light = env.sky.ambient * (0.45 + luminance(env.sky.horizon) * 0.55) + env.sky.sunPower * 0.3 * luminance(env.sky.sunColor);
  const key = light * (0.12 + luminance(env.ground.color) * 0.88) * 0.75 + luminance(env.fog.color) * 0.45;
  return Math.min(1.25, Math.max(0.4, 0.42 / Math.max(key, 0.05)));
}

/** Screen-space look: contact shading, bloom, filmic tone mapping, per-level grade, and the damage, fear and glitch reactions. */
export class PostFx {
  readonly hurt = t.uniform(0);
  readonly fear = t.uniform(0);
  readonly glitch = t.uniform(0);
  readonly flash = t.uniform(0);
  readonly focus = t.uniform(0);
  readonly fade = t.uniform(1);
  private readonly pipeline: RenderPipeline;
  private readonly scenePass: Node;
  private readonly occlusion: Node = null;

  constructor(renderer: WebGPURenderer, scene: Scene, camera: PerspectiveCamera, q: Quality, env: EnvironmentDef) {
    const grade = env.grade;
    const pass = (this.scenePass = t.pass(scene, camera));
    const src = pass.getTextureNode('output'), full = q.grade === 'full', uv = t.uv();
    const row = t.floor(uv.y.mul(38)), beat = t.floor(t.time.mul(17)), tear = t.step(this.glitch.mul(0.55).oneMinus(), t.hash(row.add(beat.mul(41))));
    const wobble = t.sin(uv.y.mul(9).add(t.time.mul(2.2))).mul(this.fear.mul(0.0035));
    const g = full ? uv.add(t.vec2(tear.mul(t.hash(row.add(beat.mul(7)).add(3)).sub(0.5)).mul(0.11).mul(this.glitch).add(wobble), 0)) : uv;
    let c: Node;
    if (full) {
      const ca = uv.sub(0.5).mul(this.hurt.mul(0.016).add(this.glitch.mul(0.02)).add(this.focus.mul(0.006)));
      c = t.vec3(src.sample(g.add(ca)).r, src.sample(g).g, src.sample(g.sub(ca)).b);
    } else c = src.sample(g).rgb;
    if (q.ao) {
      // Half resolution, then four taps between pixels: together they cover the 4x4 noise pattern of the AO pass.
      const node = (this.occlusion = ao(pass.getTextureNode('depth'), null as Node, camera) as Node), px = t.vec2(1).div(t.screenSize);
      node.resolutionScale = 0.5; node.radius.value = 0.55; node.samples.value = q.reflections ? 12 : 8; node.scale.value = 1.25; node.distanceExponent.value = 1.4;
      const tap = (x: number, y: number): Node => node.getTextureNode().sample(uv.add(px.mul(t.vec2(x, y)))).r;
      const shade = tap(-2, -2).add(tap(2, -2)).add(tap(-2, 2)).add(tap(2, 2)).mul(0.25);
      // Lamps and neon give off light of their own, so creases never darken them.
      c = c.mul(t.mix(shade, 1, t.smoothstep(0.7, 1.5, t.max(c.r, t.max(c.g, c.b)))));
    }
    if (q.bloom) { const b = bloom(src, 0.42, 0.55, 0.95) as Node; b.setResolutionScale(q.pbr ? 0.5 : 0.3); c = c.add(b.rgb); }
    c = c.add(t.vec3(0.9, 0.95, 1).mul(this.flash));
    c = t.renderOutput(t.vec4(t.max(c, 0).mul(exposureFor(env)), 1), ACESFilmicToneMapping, SRGBColorSpace).rgb;
    // Grade in display space, where contrast and saturation behave the way an artist expects.
    const tint = t.uniform(new Color(grade.tint).convertLinearToSRGB());
    c = t.mix(t.vec3(0.5), c.mul(tint), grade.contrast);
    const lum = t.dot(c, t.vec3(0.299, 0.587, 0.114));
    c = t.mix(t.vec3(lum), c, t.float(grade.saturation).sub(this.fear.mul(0.5)).sub(this.focus.mul(0.25)));
    const d = t.length(uv.sub(0.5).mul(t.vec2(1.1, 1))), vig = t.smoothstep(0.9, t.float(0.34).sub(this.fear.mul(0.12)), d);
    c = c.mul(t.mix(1, vig, 0.55));
    c = t.mix(c, t.vec3(0.75, 0.02, 0.04), t.smoothstep(0.32, 0.8, d).mul(this.hurt).mul(0.85));
    c = t.mix(c, t.vec3(0.35, 0.05, 0.5), t.smoothstep(0.42, 0.95, d).mul(this.fear).mul(t.sin(t.time.mul(4.5)).mul(0.2).add(0.55)));
    if (full) c = c.add(t.interleavedGradientNoise(t.screenCoordinate.xy.add(t.time.mul(60))).sub(0.5).mul(0.022));
    let out: Node = t.vec4(t.clamp(c, 0, 1).mul(this.fade), 1);
    if (q.fxaa) out = fxaa(out) as Node;
    this.pipeline = new RenderPipeline(renderer, out);
    this.pipeline.outputColorTransform = false;
  }
  render(): void { this.pipeline.render(); }
  dispose(): void { this.pipeline.dispose(); this.scenePass.dispose?.(); this.occlusion?.dispose(); }
}
