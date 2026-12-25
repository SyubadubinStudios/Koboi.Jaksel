import { CatmullRomCurve3, Vector3 } from 'three';
import type { RailDef } from '../contracts';

export interface RailFrame { pos: Vector3; fwd: Vector3; right: Vector3; yaw: number; }

/** Arc-length parameterised spline. `u` is the fraction of distance travelled, so speed stays constant. */
export class RailPath {
  readonly curve: CatmullRomCurve3;
  readonly length: number;
  readonly duration: number;
  readonly eyeHeight: number;

  constructor(def: RailDef) {
    this.curve = new CatmullRomCurve3(def.points.map((p) => new Vector3(p[0], p[1], p[2])), false, 'centripetal');
    this.curve.arcLengthDivisions = Math.max(200, def.points.length * 40);
    this.curve.updateArcLengths();
    this.length = this.curve.getLength();
    this.duration = def.duration;
    this.eyeHeight = def.eyeHeight;
  }

  point(u: number, out = new Vector3()): Vector3 { return this.curve.getPointAt(Math.min(1, Math.max(0, u)), out); }

  /** Ground-level frame with a horizontal forward axis. */
  frame(u: number): RailFrame {
    const c = Math.min(1, Math.max(0, u));
    const pos = this.point(c);
    const fwd = this.curve.getTangentAt(Math.min(0.9999, c));
    fwd.y = 0;
    if (fwd.lengthSq() < 1e-8) fwd.set(0, 0, -1);
    fwd.normalize();
    const right = new Vector3(-fwd.z, 0, fwd.x);
    return { pos, fwd, right, yaw: Math.atan2(-fwd.x, -fwd.z) };
  }

  /** Local (right, up, forward) offset to world space. */
  static place(f: RailFrame, x: number, y: number, z: number, out = new Vector3()): Vector3 {
    return out.copy(f.pos).addScaledVector(f.right, x).addScaledVector(f.fwd, z).setY(f.pos.y + y);
  }
}
