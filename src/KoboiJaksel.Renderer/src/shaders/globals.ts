import { Color, Vector3, Vector4 } from 'three';
import { noiseTexture } from './noise';
import { t, type Node } from './tsl';

export const MAX_LIGHTS = 10;

/** Values shared by every shader in a scene. Updated once per frame on the CPU. */
export const U = {
  /** 0..1.5: brightness of lamps and neon; blackout and horror flicker drive this. */
  lamp: t.uniform(1), rim: t.uniform(new Color('#8fb0ff')), rimPower: t.uniform(0.5), wet: t.uniform(0),
  fogColor: t.uniform(new Color('#000')), fogNear: t.uniform(10), fogFar: t.uniform(100),
  sunDir: t.uniform(new Vector3(0, 1, 0)), glow: t.uniform(new Color('#fff')), horizon: t.uniform(new Color('#fff')), top: t.uniform(new Color('#fff')),
  /** Reality glitch, 0..1: shifts vertices and tints. */
  glitch: t.uniform(0),
};

/** xyz = position, w = radius; rgb = colour. Slots 0-1 are muzzle flash and explosions, the rest nearby lamps. */
export const lightPos = Array.from({ length: MAX_LIGHTS }, () => new Vector4(0, -999, 0, 1));
export const lightColor = Array.from({ length: MAX_LIGHTS }, () => new Vector4());
export const uLightPos: Node = t.uniformArray(lightPos, 'vec4');
export const uLightColor: Node = t.uniformArray(lightColor, 'vec4');

export const noise = (uv: Node): Node => t.texture(noiseTexture(), uv);

/**
 * Wrapped-diffuse sum of the nearest lamps. Cheaper than real point lights (no specular BRDF, no light list
 * recompiles) and it never pops because every lamp has a finite radius.
 */
export const lampLight = (count: number, p: Node, n: Node): Node => t.Fn(() => {
  const sum = t.vec3(0).toVar();
  t.Loop(count, ({ i }: { i: Node }) => {
    const a = uLightPos.element(i), d = a.xyz.sub(p).toVar(), d2 = t.dot(d, d).toVar();
    const f = t.max(0, d2.div(a.w.mul(a.w)).oneMinus()).toVar();
    const wrap = t.dot(n, d.mul(t.inverseSqrt(d2.add(0.001)))).mul(0.5).add(0.5);
    sum.addAssign(uLightColor.element(i).rgb.mul(f.mul(f).mul(wrap)));
  });
  return sum;
})();

/** Streaky reflections of the same lamps on wet ground: closest approach of the mirrored view ray to each lamp. */
export const lampStreaks = (count: number, p: Node, r: Node, sharp: Node): Node => t.Fn(() => {
  const sum = t.vec3(0).toVar();
  t.Loop(count, ({ i }: { i: Node }) => {
    const a = uLightPos.element(i), d = a.xyz.sub(p).toVar(), along = t.max(0, t.dot(d, r));
    const miss = d.sub(r.mul(along)).toVar();
    const m = t.vec3(miss.x, miss.y.mul(0.22), miss.z);
    const f = t.max(0, t.dot(d, d).div(a.w.mul(a.w).mul(3)).oneMinus());
    sum.addAssign(uLightColor.element(i).rgb.mul(t.exp(t.dot(m, m).mul(sharp).negate())).mul(f));
  });
  return sum;
})();

/** Range fog that picks up the sun or neon glow, so distance reads as light rather than grey. */
export function sceneFog(): Node {
  const v = t.positionWorld.sub(t.cameraPosition), dist = t.length(v);
  const toward = t.pow(t.max(0, t.dot(v.div(dist), U.sunDir)), 5);
  return t.fog(t.mix(U.fogColor, U.glow, toward.mul(0.35)), t.smoothstep(U.fogNear, U.fogFar, dist).mul(0.96));
}
/** For additive effects, which must fade out in fog instead of blending to its colour. */
export const fogFade = (): Node => t.smoothstep(U.fogNear, U.fogFar, t.length(t.positionWorld.sub(t.cameraPosition))).oneMinus();
