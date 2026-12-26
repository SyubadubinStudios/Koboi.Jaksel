import { BackSide, Color, DataTexture, EquirectangularReflectionMapping, FloatType, LinearFilter, Mesh, RGBAFormat, SphereGeometry, type Vector3 } from 'three';
import { MeshBasicNodeMaterial } from 'three/webgpu';
import type { EnvironmentDef } from '../contracts';
import { U, noise } from './globals';
import { t, type Node } from './tsl';

export type Backdrop = 'city' | 'hills' | 'none';

/** Sky dome: gradient, sun or moon glow, stars, drifting clouds and a procedural skyline or ridge on the horizon. */
export function createSky(env: EnvironmentDef, backdrop: Backdrop, clouds: boolean): Mesh {
  const d = t.normalize(t.positionLocal), el = d.y;
  const sky = t.mix(U.horizon, U.top, t.pow(t.clamp(el.mul(1.7), 0, 1), 0.55));
  const toward = t.max(0, t.dot(d, U.sunDir));
  let c: Node = sky.add(U.glow.mul(t.pow(toward, 7).mul(0.55).add(t.pow(toward, 90).mul(0.9))));
  if (clouds) {
    const uv = d.xz.div(t.max(el, 0.02).add(0.22)).mul(0.11);
    const n = noise(uv.add(t.time.mul(0.0025))).a.mul(0.6).add(noise(uv.mul(2.3).sub(t.time.mul(0.002))).r.mul(0.4));
    const cover = t.smoothstep(0.42, 0.85, n).mul(t.smoothstep(0.02, 0.25, el));
    c = t.mix(c, t.mix(U.top.mul(0.7), U.horizon.add(U.glow.mul(toward.mul(0.35))), 0.55), cover.mul(0.6));
  }
  if (env.sky.stars) {
    const g = t.floor(d.mul(150)), h = t.hash(g.x.add(g.y.mul(157)).add(g.z.mul(797)).add(4000));
    c = c.add(t.step(0.9975, h).mul(t.sin(t.time.mul(2).add(h.mul(9000))).mul(0.35).add(0.75)).mul(t.smoothstep(0.05, 0.4, el)));
  }
  if (env.sky.moon) {
    const m = t.smoothstep(0.9985, 0.9989, toward);
    c = t.mix(c, t.vec3(1.5, 1.45, 1.25).mul(noise(d.xy.mul(9)).a.mul(0.3).add(0.75)), m);
  }
  const az = t.atan(d.x, d.z).div(Math.PI * 2).add(0.5);
  if (backdrop === 'city') {
    const k = az.mul(120), id = t.floor(k), h = t.hash(id).mul(0.15).mul(t.hash(id.add(77)).mul(0.6).add(0.4)).add(0.03);
    const inside = t.step(el, h).mul(t.step(-0.05, el)), fx = t.fract(k.mul(5)), fy = t.fract(el.mul(170));
    const seed = t.hash(t.floor(k.mul(5)).add(t.floor(el.mul(170)).mul(619)).add(900));
    const win = t.step(0.72, seed).mul(t.step(0.3, fx)).mul(t.step(0.35, fy));
    const body = t.mix(U.fogColor.mul(0.75), U.top.mul(0.5), 0.45).add(t.mix(t.vec3(1, 0.7, 0.35), t.vec3(0.5, 0.8, 1), t.step(0.93, seed)).mul(win).mul(0.55).mul(U.lamp));
    c = t.mix(c, body, inside);
  } else if (backdrop === 'hills') {
    const ridge = (f: number, a: number, o: number): Node => noise(t.vec2(az.mul(f), o)).r.mul(a);
    const far = t.step(el, ridge(2, 0.3, 0.13).sub(0.03)), near = t.step(el, ridge(4, 0.2, 0.61).sub(0.035));
    c = t.mix(c, t.mix(U.horizon, U.fogColor, 0.55), far);
    c = t.mix(c, U.fogColor.mul(0.72), near);
  }
  c = t.mix(U.fogColor, c, t.smoothstep(-0.02, 0.13, el));
  const m = new MeshBasicNodeMaterial({ side: BackSide, depthWrite: false });
  m.fog = false;
  (m as { colorNode: Node }).colorNode = c;
  const mesh = new Mesh(new SphereGeometry(380, 40, 20), m);
  mesh.frustumCulled = false; mesh.renderOrder = -10; mesh.name = 'sky';
  return mesh;
}

/** Tiny HDR panorama of the same sky plus coloured lamp blobs; three turns it into image-based lighting. */
export function skyReflection(env: EnvironmentDef, sunDir: Vector3): DataTexture {
  const w = 64, h = 32, data = new Float32Array(w * h * 4);
  const top = new Color(env.sky.top), hor = new Color(env.sky.horizon), glow = new Color(env.sky.glow), ground = new Color(env.ground.color), lamp = new Color(env.lamps.color), c = new Color();
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const el = (0.5 - (y + 0.5) / h) * Math.PI, az = ((x + 0.5) / w) * Math.PI * 2 - Math.PI;
    const dx = Math.cos(el) * Math.cos(az), dy = Math.sin(el), dz = Math.cos(el) * Math.sin(az);
    if (dy >= 0) c.copy(hor).lerp(top, Math.min(1, dy * 1.6)); else c.copy(hor).lerp(ground, Math.min(1, -dy * 4)).multiplyScalar(0.6);
    const s = Math.max(0, dx * sunDir.x + dy * sunDir.y + dz * sunDir.z);
    let r = c.r + glow.r * s ** 8 * 0.9, g = c.g + glow.g * s ** 8 * 0.9, b = c.b + glow.b * s ** 8 * 0.9;
    // Rows of lamps either side of the road give metal and wet surfaces something to catch.
    if (Math.abs(dy - 0.24) < 0.1 && x % 8 < 2) { r += lamp.r * 5; g += lamp.g * 5; b += lamp.b * 5; }
    const o = (y * w + x) * 4;
    data[o] = r; data[o + 1] = g; data[o + 2] = b; data[o + 3] = 1;
  }
  const tex = new DataTexture(data, w, h, RGBAFormat, FloatType);
  tex.mapping = EquirectangularReflectionMapping; tex.magFilter = tex.minFilter = LinearFilter; tex.needsUpdate = true;
  return tex;
}

/** Studio softbox HDR panorama for Armory and Album previews, giving brushed steel, glass and skin realistic reflections. */
export function studioReflection(): DataTexture {
  const w = 64, h = 32, data = new Float32Array(w * h * 4);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const el = (0.5 - (y + 0.5) / h) * Math.PI, az = ((x + 0.5) / w) * Math.PI * 2 - Math.PI;
    const dx = Math.cos(el) * Math.cos(az), dy = Math.sin(el), dz = Math.cos(el) * Math.sin(az);
    const up = Math.max(0, dy * 0.5 + 0.5);
    let r = 0.14 + up * 0.28, g = 0.15 + up * 0.3, b = 0.19 + up * 0.34;
    // Key softbox (warm white, upper right front)
    const k = Math.max(0, dx * 0.55 + dy * 0.62 + dz * 0.56);
    if (k > 0.72) { const s = ((k - 0.72) / 0.28) ** 2 * 3.8; r += s * 1.05; g += s * 0.98; b += s * 0.88; }
    // Cool fill softbox (left side)
    const f = Math.max(0, -dx * 0.78 + dy * 0.35 + dz * 0.52);
    if (f > 0.7) { const s = ((f - 0.7) / 0.3) ** 2 * 2.1; r += s * 0.72; g += s * 0.86; b += s * 1.1; }
    // Crisp rim strip behind
    const rim = Math.max(0, -dx * 0.25 + dy * 0.4 - dz * 0.88);
    if (rim > 0.76) { const s = ((rim - 0.76) / 0.24) ** 2 * 2.8; r += s * 1.05; g += s * 0.82; b += s * 0.95; }
    // Ground bounce
    if (dy < 0) { const gnd = Math.min(1, -dy * 2.5); r *= 1 - gnd * 0.55; g *= 1 - gnd * 0.55; b *= 1 - gnd * 0.5; }
    const o = (y * w + x) * 4;
    data[o] = r; data[o + 1] = g; data[o + 2] = b; data[o + 3] = 1;
  }
  const tex = new DataTexture(data, w, h, RGBAFormat, FloatType);
  tex.mapping = EquirectangularReflectionMapping; tex.magFilter = tex.minFilter = LinearFilter; tex.needsUpdate = true;
  return tex;
}
