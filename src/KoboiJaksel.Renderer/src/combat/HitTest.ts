import type { Ray, Vector3 } from 'three';

export type ZoneName = 'head' | 'body' | 'arm' | 'leg' | 'weapon' | 'weak';
/** Capsule in world space; a === b gives a sphere. */
export interface Zone { name: ZoneName; ax: number; ay: number; az: number; bx: number; by: number; bz: number; r: number; index: number; }

/**
 * Ray against capsule. Returns distance along the ray to the closest approach, or -1.
 * Approximate at the caps, which is what an arcade shooter wants: forgiving and allocation-free.
 */
export function rayCapsule(ray: Ray, z: Zone, inflate = 0): number {
  const o = ray.origin, d = ray.direction;
  const ux = z.bx - z.ax, uy = z.by - z.ay, uz = z.bz - z.az;
  const wx = o.x - z.ax, wy = o.y - z.ay, wz = o.z - z.az;
  const b = d.x * ux + d.y * uy + d.z * uz;
  const c = ux * ux + uy * uy + uz * uz;
  const dd = d.x * wx + d.y * wy + d.z * wz;
  const e = ux * wx + uy * wy + uz * wz;
  const den = c - b * b;
  let s = c < 1e-9 ? 0 : den < 1e-9 ? 0 : (e - b * dd) / den;
  s = s < 0 ? 0 : s > 1 ? 1 : s;
  let t = b * s - dd;
  if (t < 0) return -1;
  const px = wx + d.x * t - ux * s, py = wy + d.y * t - uy * s, pz = wz + d.z * t - uz * s;
  const r = z.r + inflate;
  const q = px * px + py * py + pz * pz;
  if (q > r * r) return -1;
  t -= Math.sqrt(r * r - q);
  return t < 0 ? 0 : t;
}

export function raySphere(ray: Ray, c: Vector3, r: number): number {
  const x = c.x - ray.origin.x, y = c.y - ray.origin.y, z = c.z - ray.origin.z;
  const t = x * ray.direction.x + y * ray.direction.y + z * ray.direction.z;
  if (t < 0) return -1;
  const q = x * x + y * y + z * z - t * t;
  return q > r * r ? -1 : Math.max(0, t - Math.sqrt(r * r - q));
}

const PRIORITY: Record<ZoneName, number> = { weak: 0, head: 1, weapon: 2, arm: 3, leg: 3, body: 4 };

/** Best zone under the ray: precise zones win over the torso behind them. */
export function pickZone(ray: Ray, zones: readonly Zone[], inflate = 0): { zone: Zone; t: number } | null {
  let best: Zone | null = null, bt = 0;
  for (const z of zones) {
    if (z.r <= 0) continue;
    const t = rayCapsule(ray, z, inflate);
    if (t < 0) continue;
    if (!best || PRIORITY[z.name] < PRIORITY[best.name] || (PRIORITY[z.name] === PRIORITY[best.name] && t < bt)) { best = z; bt = t; }
  }
  return best ? { zone: best, t: bt } : null;
}
