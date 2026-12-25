import { Color, type Material } from 'three';
import { MeshBasicNodeMaterial, MeshLambertNodeMaterial, MeshStandardNodeMaterial } from 'three/webgpu';
import type { EnvironmentDef } from '../contracts';
import type { Quality } from '../engine/Quality';
import { U, lampLight, lampStreaks, noise } from './globals';
import { t, type Node } from './tsl';

interface Surface { color: Node; rough: Node; puddle: Node; bump: Node; bumpScale: number; glow?: Node; }
const lin = (hex: string): Node => t.uniform(new Color(hex));
const band = (v: Node, at: number, w: number): Node => t.smoothstep(w, w * 0.6, t.abs(v.sub(at)));

/** Surface recipes. `x` is metres across the road, `s` metres along it. */
function surface(type: string, base: Node, accent: Node, wet: number, width: number, x: Node, s: Node): Surface {
  const p = t.vec2(x, s), n = noise(p.mul(0.13)), fine = noise(p.mul(0.9)), soft = noise(p.mul(0.045));
  const grit = base.mul(n.r.mul(0.7).add(fine.b.mul(0.25)).add(0.45));
  const puddle = t.smoothstep(1 - wet * 0.72, 1.12 - wet * 0.72, soft.a).mul(Math.min(1, wet * 1.3));
  const dry: Surface = { color: grit, rough: t.float(0.92 - wet * 0.38), puddle, bump: fine.r, bumpScale: 0.35 };
  switch (type) {
    case 'asphalt': {
      const half = width / 2, worn = t.smoothstep(0.25, 0.55, n.r);
      const dash = t.step(0.45, t.fract(s.mul(0.125))), lanes = band(x, -width / 6, 0.09).add(band(x, width / 6, 0.09)).mul(dash);
      const edges = band(x, half - 0.45, 0.08).add(band(x, -half + 0.45, 0.08));
      const cracks = t.smoothstep(0.035, 0.0, noise(p.mul(0.031)).g).mul(t.smoothstep(0.45, 0.7, soft.r)).mul(0.5);
      return { ...dry, color: t.mix(grit.mul(cracks.oneMinus()), accent.mul(0.75), lanes.add(edges).mul(worn).mul(0.85)) };
    }
    case 'tile': {
      const u = p.div(1.5), f = t.fract(u), c = t.floor(u), h = t.hash(c.x.add(c.y.mul(31)).add(700));
      const grout = t.max(t.step(f.x, 0.025), t.step(f.y, 0.025)), strip = band(t.abs(x), width / 2 - 1.1, 0.22);
      return { color: t.mix(t.mix(base.mul(h.mul(0.14).add(0.86)).mul(n.r.mul(0.18).add(0.88)), base.mul(0.45), grout), accent, strip.mul(0.85)), rough: t.mix(0.2, 0.9, grout), puddle: puddle.mul(0.7), bump: fine.b, bumpScale: 0.04 };
    }
    case 'stone': {
      const row = t.floor(s.mul(1.4)), u = t.vec2(x.mul(0.9).add(t.fract(row.mul(0.5))), s.mul(1.4)), f = t.fract(u), c = t.floor(u), h = t.hash(c.x.add(c.y.mul(43)).add(500));
      const gap = t.max(t.max(t.smoothstep(0.07, 0.02, f.x), t.smoothstep(0.93, 0.98, f.x)), t.max(t.smoothstep(0.1, 0.03, f.y), t.smoothstep(0.9, 0.97, f.y)));
      return { color: t.mix(t.mix(base, accent, t.step(0.86, h).mul(0.12)).mul(h.mul(0.3).add(0.7)).mul(n.r.mul(0.5).add(0.75)), base.mul(0.25), gap), rough: t.mix(0.72, 1, gap), puddle, bump: gap.oneMinus().mul(0.6).add(fine.r.mul(0.4)), bumpScale: 0.5 };
    }
    case 'grass': {
      const blades = noise(t.vec2(x.mul(2.1), s.mul(0.7))).b, patch = t.smoothstep(0.35, 0.7, n.a), path = t.smoothstep(2.6, 1.1, t.abs(x.add(n.a.sub(0.5).mul(1.6))));
      const green = t.mix(base, accent, patch.mul(0.5)).mul(blades.mul(0.7).add(0.55));
      return { ...dry, color: t.mix(green, t.vec3(0.13, 0.085, 0.05).mul(fine.r.add(0.6)), path.mul(0.65)), bumpScale: 0.6 };
    }
    case 'mud': return { ...dry, color: t.mix(grit, accent.mul(0.5), t.smoothstep(0.5, 0.8, n.a).mul(0.35)), rough: t.float(0.85), bumpScale: 0.7 };
    case 'sand': {
      const ripple = t.sin(s.mul(5).add(n.a.mul(9)).add(x.mul(0.8))).mul(0.5).add(0.5);
      return { ...dry, color: base.mul(ripple.mul(0.12).add(0.86)).mul(fine.b.mul(0.2).add(0.86)), bump: ripple.mul(0.6).add(fine.b.mul(0.4)), bumpScale: 0.35 };
    }
    case 'seabed': {
      const a = noise(p.mul(0.05).add(t.time.mul(0.012))).g, b = noise(p.mul(0.062).sub(t.time.mul(0.016))).g;
      return { ...dry, glow: accent.mul(t.pow(t.min(a, b).oneMinus(), 9).mul(0.4)) };
    }
    case 'snow': return { ...dry, color: base.mul(n.r.mul(0.2).add(0.86)).add(t.step(0.93, fine.b).mul(t.sin(t.time.mul(3).add(s.mul(20)))).mul(0.12)), rough: t.float(0.7), bumpScale: 0.4 };
    case 'metal': {
      const u = p.div(t.vec2(2.4, 3)), f = t.fract(u), seam = t.max(t.step(f.x, 0.012), t.step(f.y, 0.012)), dots = t.step(0.8, t.sin(x.mul(26)).mul(t.sin(s.mul(26))));
      const hazard = t.step(0.5, t.fract(x.add(s).mul(0.8))), edge = band(t.abs(x), width / 2 - 0.5, 0.3);
      return { color: t.mix(t.mix(base.mul(n.r.mul(0.4).add(0.75)).add(dots.mul(0.03)), base.mul(0.25), seam), t.mix(t.vec3(0.02, 0.02, 0.025), accent, hazard), edge), rough: t.float(0.4), puddle: puddle.mul(0.6), bump: seam.oneMinus().add(dots.mul(0.3)), bumpScale: 0.15 };
    }
    default: return dry;
  }
}

function assign(m: MeshStandardNodeMaterial | MeshLambertNodeMaterial, s: Surface, q: Quality, reflection: Node | null): void {
  // Slope of the bump signal in world X and Z. Derivatives are free of extra texture reads.
  const dx = t.dFdx(t.positionWorld), dy = t.dFdy(t.positionWorld), bx = t.dFdx(s.bump), by = t.dFdy(s.bump);
  const grad = dx.mul(bx).div(t.dot(dx, dx).add(1e-4)).add(dy.mul(by).div(t.dot(dy, dy).add(1e-4)));
  const fade = t.smoothstep(26, 5, t.length(t.positionWorld.sub(t.cameraPosition)));
  const n = t.normalize(t.normalWorldGeometry.sub(t.clamp(grad, -1.4, 1.4).mul(s.bumpScale * 0.22).mul(fade).mul(s.puddle.oneMinus()))).toVar();
  (m as { normalNode: Node }).normalNode = t.normalize(t.cameraViewMatrix.mul(t.vec4(n, 0)).xyz);
  const albedo = s.color.mul(s.puddle.mul(-0.55).add(1)).toVar();
  (m as { colorNode: Node }).colorNode = albedo;
  if (m instanceof MeshStandardNodeMaterial) { (m as { roughnessNode: Node }).roughnessNode = t.mix(s.rough, 0.07, s.puddle); m.envMapIntensity = 0.7; m.metalness = 0.02; }
  const view = t.normalize(t.positionWorld.sub(t.cameraPosition)), r = t.reflect(view, n);
  const fres = t.pow(t.max(0, t.dot(n, view).negate()).oneMinus(), 4), gloss = t.clamp(s.puddle.add(s.rough.oneMinus().mul(0.5)), 0, 1);
  let glow = albedo.mul(lampLight(q.lights, t.positionWorld, n)).add(lampStreaks(q.lights, t.positionWorld, r, t.mix(0.9, 1.6, s.puddle)).mul(gloss.mul(0.62).mul(fres.mul(1.4).add(0.4))));
  if (!q.pbr) glow = glow.add(t.mix(U.horizon, U.top, t.clamp(r.y, 0, 1)).mul(gloss.mul(fres.add(0.05)).mul(0.5)));
  if (reflection) glow = glow.add(reflection.rgb.mul(gloss.mul(fres.mul(0.9).add(0.16)).mul(0.85)));
  if (s.glow) glow = glow.add(s.glow);
  (m as { emissiveNode: Node }).emissiveNode = glow;
}

/** Road material. The road ribbon stores (across, along) metres in its UVs. */
export function groundMaterial(env: EnvironmentDef, q: Quality, reflection: Node | null): Material {
  const uv = t.uv(), x = uv.x, s = uv.y, g = env.ground;
  if (g.type === 'water') return waterMaterial(env, q, reflection);
  const m = q.pbr ? new MeshStandardNodeMaterial() : new MeshLambertNodeMaterial();
  assign(m, surface(g.type, lin(g.color), lin(g.accent), g.wet, g.width, x, s), q, reflection);
  return m;
}

export function shoulderMaterial(env: EnvironmentDef, q: Quality): Material {
  const uv = t.uv(), kind = env.shoulder?.type ?? (env.layout === 'street' ? 'stone' : env.ground.type);
  if (kind === 'water') return waterMaterial({ ...env, ground: { ...env.ground, color: env.shoulder?.color ?? env.ground.color } }, q, null);
  const m = q.pbr ? new MeshStandardNodeMaterial() : new MeshLambertNodeMaterial();
  const c = env.shoulder?.color ?? env.ground.color;
  assign(m, surface(kind === 'asphalt' ? 'mud' : kind, lin(c).mul(env.shoulder ? 1 : 1.35), lin(env.ground.accent), env.ground.wet * 0.6, 200, uv.x, uv.y), q, null);
  return m;
}

function waterMaterial(env: EnvironmentDef, q: Quality, reflection: Node | null): Material {
  const p = t.positionWorld.xz, a = noise(p.mul(0.05).add(t.vec2(t.time.mul(0.013), t.time.mul(0.02)))), b = noise(p.mul(0.14).sub(t.vec2(t.time.mul(0.024), t.time.mul(0.01))));
  const n = t.normalize(t.vec3(a.r.sub(0.5).add(b.b.sub(0.5).mul(0.5)), 1.5, b.r.sub(0.5).add(a.b.sub(0.5).mul(0.5)))).toVar();
  const view = t.normalize(t.positionWorld.sub(t.cameraPosition)), r = t.reflect(view, n).toVar(), fres = t.pow(t.max(0, t.dot(n, view).negate()).oneMinus(), 3).mul(0.85).add(0.06);
  const sky = t.mix(U.horizon, U.top, t.pow(t.clamp(r.y, 0, 1), 0.6)).add(U.glow.mul(t.pow(t.max(0, t.dot(r, U.sunDir)), 60).mul(1.6)));
  const deep = lin(env.ground.color).mul(a.a.mul(0.5).add(0.55)), foam = t.smoothstep(0.62, 0.75, b.r.mul(0.6).add(a.g.mul(0.5))).mul(0.18);
  let c = t.mix(deep, reflection ? t.mix(sky, reflection.rgb, 0.6) : sky, fres).add(lin(env.ground.accent).mul(foam));
  c = c.add(lampStreaks(q.lights, t.positionWorld, r, t.float(1.1)).mul(0.35)).add(deep.mul(lampLight(q.lights, t.positionWorld, n)).mul(0.7));
  const m = new MeshBasicNodeMaterial();
  (m as { colorNode: Node }).colorNode = c;
  return m;
}

/** Interior shell: panelled walls with a lit trim line; ceilings get rows of light panels. */
export function wallMaterial(env: EnvironmentDef, q: Quality, part: 'wall' | 'ceiling'): Material {
  const room = env.room!, uv = t.uv(), m = q.pbr ? new MeshStandardNodeMaterial() : new MeshLambertNodeMaterial();
  const base = lin(part === 'wall' ? room.wall : room.ceiling), trim = lin(room.trim), n = noise(uv.mul(0.17));
  const f = t.fract(uv.x.div(3)), seam = t.step(f, 0.012);
  if (part === 'wall') {
    const line = band(uv.y, room.height * 0.62, 0.09), skirt = t.step(uv.y, 0.35), upper = t.smoothstep(room.height, room.height * 0.3, uv.y).mul(0.45).add(0.55);
    (m as { colorNode: Node }).colorNode = t.mix(base.mul(n.r.mul(0.25).add(0.8)).mul(upper), base.mul(0.3), t.max(seam, skirt));
    (m as { emissiveNode: Node }).emissiveNode = trim.mul(line).mul(U.lamp.mul(1.5)).add(base.mul(lampLight(q.lights, t.positionWorld, t.normalWorld)).mul(0.8));
  } else {
    const cell = t.vec2(t.fract(uv.x.div(5)), t.fract(uv.y.div(5).add(0.5))), id = t.hash(t.floor(uv.x.div(5)).add(t.floor(uv.y.div(5).add(0.5)).mul(17)).add(60));
    const panel = t.step(0.28, cell.x).mul(t.step(cell.x, 0.72)).mul(t.step(0.38, cell.y)).mul(t.step(cell.y, 0.62));
    const bad = t.step(0.9, id).mul(t.step(0.4, t.fract(t.sin(t.time.mul(23).add(id.mul(80))).mul(3)))).oneMinus();
    (m as { colorNode: Node }).colorNode = base.mul(n.r.mul(0.2).add(0.6));
    (m as { emissiveNode: Node }).emissiveNode = lin(env.lamps.color).mul(panel).mul(bad).mul(U.lamp.mul(2.1));
  }
  if (m instanceof MeshStandardNodeMaterial) m.roughness = 0.75;
  return m;
}
