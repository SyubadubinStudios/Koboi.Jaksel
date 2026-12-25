import { BufferGeometry, Float32BufferAttribute } from 'three';
import { RailPath } from '../camera/RailPath';
import { LEAD_IN, LEAD_OUT, frameAt } from './placement';

export interface ProfilePoint { x: number; y: number; /** Texture coordinate across; defaults to x. */ u?: number; }

/** Sweep a cross-section along the rail. UVs are metres: (across, along), or (along, height) for walls. */
export function ribbon(path: RailPath, profile: ProfilePoint[], opts: { step?: number; lift?: (x: number, s: number) => number; wall?: boolean } = {}): BufferGeometry {
  const step = opts.step ?? 2.5, from = -LEAD_IN, to = path.length + LEAD_OUT, rows = Math.ceil((to - from) / step) + 1, cols = profile.length;
  const pos = new Float32Array(rows * cols * 3), uv = new Float32Array(rows * cols * 2), index = new Uint32Array((rows - 1) * (cols - 1) * 6);
  for (let r = 0; r < rows; r++) {
    const s = from + r * step, f = frameAt(path, s);
    for (let c = 0; c < cols; c++) {
      const p = profile[c]!, i = r * cols + c, y = p.y + (opts.lift?.(p.x, s) ?? 0);
      pos[i * 3] = f.pos.x + f.right.x * p.x; pos[i * 3 + 1] = f.pos.y + y; pos[i * 3 + 2] = f.pos.z + f.right.z * p.x;
      uv[i * 2] = opts.wall ? s : (p.u ?? p.x); uv[i * 2 + 1] = opts.wall ? p.y : s;
    }
  }
  let k = 0;
  for (let r = 0; r < rows - 1; r++) for (let c = 0; c < cols - 1; c++) {
    const a = r * cols + c, b = a + 1, d = a + cols, e = d + 1;
    index[k++] = a; index[k++] = b; index[k++] = d; index[k++] = b; index[k++] = e; index[k++] = d;
  }
  const g = new BufferGeometry();
  g.setAttribute('position', new Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new Float32BufferAttribute(uv, 2));
  g.setIndex(Array.from(index));
  g.computeVertexNormals();
  return g;
}
