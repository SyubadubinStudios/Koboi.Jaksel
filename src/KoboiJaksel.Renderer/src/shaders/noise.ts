import { DataTexture, LinearFilter, LinearMipmapLinearFilter, RGBAFormat, RepeatWrapping, UnsignedByteType } from 'three';
import { Rng } from '../engine/Rng';

const SIZE = 256;

/** Tileable value noise with quintic-ish smoothing. */
function valueNoise(rng: Rng, cells: number): (x: number, y: number) => number {
  const g = Float32Array.from({ length: cells * cells }, () => rng.next());
  return (x, y) => {
    const fx = (x / SIZE) * cells, fy = (y / SIZE) * cells;
    const x0 = Math.floor(fx) % cells, y0 = Math.floor(fy) % cells, x1 = (x0 + 1) % cells, y1 = (y0 + 1) % cells;
    let u = fx - Math.floor(fx), v = fy - Math.floor(fy);
    u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v);
    const a = g[y0 * cells + x0]!, b = g[y0 * cells + x1]!, c = g[y1 * cells + x0]!, d = g[y1 * cells + x1]!;
    return (a + (b - a) * u) * (1 - v) + (c + (d - c) * u) * v;
  };
}

let shared: DataTexture | null = null;

/**
 * One small texture replaces procedural noise in every shader: R fractal detail, G cell distance (cobbles, caustics),
 * B fine grain, A large soft shapes (puddles, clouds). Sampling it is far cheaper than Perlin noise on integrated GPUs.
 */
export function noiseTexture(): DataTexture {
  if (shared) return shared;
  const rng = new Rng(7), oct = [4, 8, 16, 32, 64].map((c) => valueNoise(rng, c)), soft = [3, 6, 12].map((c) => valueNoise(rng, c)), grain = valueNoise(rng, 128);
  const cells = 9, pts = Array.from({ length: cells * cells }, () => [rng.next(), rng.next()] as const);
  const data = new Uint8Array(SIZE * SIZE * 4);
  for (let y = 0; y < SIZE; y++) for (let x = 0; x < SIZE; x++) {
    let r = 0, amp = 0.5;
    for (const n of oct) { r += n(x, y) * amp; amp *= 0.5; }
    const a = soft[0]!(x, y) * 0.55 + soft[1]!(x, y) * 0.3 + soft[2]!(x, y) * 0.15;
    const cx = (x / SIZE) * cells, cy = (y / SIZE) * cells;
    let d1 = 9, d2 = 9;
    for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) {
      const gx = Math.floor(cx) + i, gy = Math.floor(cy) + j, p = pts[((gy + cells) % cells) * cells + ((gx + cells) % cells)]!;
      const d = Math.hypot(gx + p[0] - cx, gy + p[1] - cy);
      if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) d2 = d;
    }
    const o = (y * SIZE + x) * 4;
    data[o] = Math.min(255, r * 268); data[o + 1] = Math.min(255, (d2 - d1) * 255); data[o + 2] = grain(x, y) * 255;
    data[o + 3] = Math.min(255, Math.max(0, (a - 0.25) * 2 * 255));
  }
  const tex = new DataTexture(data, SIZE, SIZE, RGBAFormat, UnsignedByteType);
  tex.wrapS = tex.wrapT = RepeatWrapping;
  tex.magFilter = LinearFilter; tex.minFilter = LinearMipmapLinearFilter;
  tex.generateMipmaps = true; tex.anisotropy = 4; tex.needsUpdate = true;
  return (shared = tex);
}
