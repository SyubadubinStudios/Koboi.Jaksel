import { PerspectiveCamera, Ray, Vector3 } from 'three';
import { clamp, damp, smooth, wrapAngle } from '../engine/math';
import { RailPath, type RailFrame } from './RailPath';

const LOOK_AHEAD = 7;

/**
 * Moves along a RailPath. Covers what the design's sketch leaves out: arc-length speed, eased encounter locks,
 * branch blending, look targets, cover/dodge offsets and head bob. Holds no GPU state, so tests can run it.
 */
export class RailCamera {
  readonly camera = new PerspectiveCamera(53, 16 / 9, 0.08, 420);
  time = 0;
  locked = false;
  /** 0 = standing, 1 = fully behind cover. */
  crouch = 0;
  /** Sideways lean from dodging, metres. */
  sway = 0;
  panX = 0;
  panY = 0;
  private speed = 0;
  private yaw = 0;
  private pitch = 0;
  private lookYaw = 0;
  private lookPitch = 0;
  private bob = 0;
  private blendFrom: RailPath | null = null;
  private blend = 1;
  private readonly tmp = new Vector3();
  private readonly tmp2 = new Vector3();

  constructor(public path: RailPath) { this.snap(); }

  get u(): number { return clamp(this.time / this.path.duration, 0, 1); }
  get moving(): number { return this.speed; }
  frame(): RailFrame { return this.path.frame(this.u); }

  snap(): void {
    const f = this.frame();
    this.yaw = f.yaw; this.pitch = 0;
    this.apply(0);
  }

  /** Switch to another rail that shares the travelled prefix; the difference is blended away. */
  branchTo(path: RailPath): void { this.blendFrom = this.path; this.path = path; this.blend = 0; }

  /** World-space point the camera should favour (boss, duel opponent); null returns to the rail direction. */
  lookAt(target: Vector3 | null): void {
    if (!target) { this.lookYaw = 0; this.lookPitch = 0; return; }
    const f = this.frame();
    const d = this.tmp.copy(target).sub(f.pos);
    const flat = Math.hypot(d.x, d.z) || 1;
    this.lookYaw = clamp(wrapAngle(Math.atan2(-d.x, -d.z) - f.yaw), -0.7, 0.7);
    this.lookPitch = clamp(Math.atan2(d.y - this.path.eyeHeight, flat), -0.35, 0.5);
  }

  update(dt: number): void {
    this.speed = damp(this.speed, this.locked ? 0 : 1, this.locked ? 5 : 2.2, dt);
    if (this.locked && this.speed < 0.004) this.speed = 0;
    this.time = Math.min(this.path.duration, this.time + dt * this.speed);
    this.blend = Math.min(1, this.blend + dt / 2.2);
    this.apply(dt);
  }

  private apply(dt: number): void {
    const p = this.path.point(this.u, this.tmp2);
    const ahead = Math.min(1, this.u + LOOK_AHEAD / this.path.length);
    const f = this.path.frame(this.u);
    let railYaw = f.yaw;
    if (ahead > this.u + 1e-4) {
      const a = this.path.point(ahead, this.tmp);
      railYaw = Math.atan2(-(a.x - p.x), -(a.z - p.z));
    }
    if (this.blendFrom && this.blend < 1) {
      const k = smooth(this.blend);
      p.lerpVectors(this.blendFrom.point(this.u, this.tmp), p, k);
    } else this.blendFrom = null;

    const targetYaw = railYaw + this.lookYaw - this.panX * 0.2;
    const targetPitch = this.lookPitch + this.panY * 0.1;
    if (dt === 0) { this.yaw = targetYaw; this.pitch = targetPitch; }
    else {
      this.yaw += wrapAngle(targetYaw - this.yaw) * (1 - Math.exp(-4.5 * dt));
      this.pitch = damp(this.pitch, targetPitch, 4.5, dt);
    }
    this.bob += dt * this.speed * 8.5;
    const step = this.speed * 0.035;
    const cam = this.camera;
    cam.position.set(p.x, p.y + this.path.eyeHeight - this.crouch * 0.85 + Math.sin(this.bob) * step, p.z);
    cam.position.x += f.right.x * (this.sway + Math.cos(this.bob * 0.5) * step);
    cam.position.z += f.right.z * (this.sway + Math.cos(this.bob * 0.5) * step);
    cam.rotation.set(this.pitch, this.yaw, -this.sway * 0.09, 'YXZ');
    cam.updateMatrixWorld();
  }

  /** Aim ray for normalised device coordinates (-1..1). */
  ray(nx: number, ny: number, out = new Ray()): Ray {
    out.origin.setFromMatrixPosition(this.camera.matrixWorld);
    out.direction.set(nx, ny, 0.5).unproject(this.camera).sub(out.origin).normalize();
    return out;
  }
}
