import type { RendererSettings } from '../contracts';

export interface Quality {
  name: RendererSettings['quality'];
  /** Upper bound for the pixel ratio; dynamic resolution moves below it. */
  scale: number; pbr: boolean; lights: number; bloom: boolean; ao: boolean; fxaa: boolean;
  shadows: 0 | 1 | 2; shadowSize: number; reflections: boolean; particles: number; weather: number; debris: number; view: number; grade: 'basic' | 'full';
}

/**
 * Presets from the design document. "competitive" keeps the image clean and cheap: no bloom haze, little weather,
 * short view, so targets read well at high frame rates.
 */
export const QUALITY: Record<RendererSettings['quality'], Quality> = {
  low: { name: 'low', scale: 0.7, pbr: false, lights: 4, bloom: false, ao: false, fxaa: false, shadows: 0, shadowSize: 0, reflections: false, particles: 350, weather: 0.3, debris: 0, view: 75, grade: 'basic' },
  medium: { name: 'medium', scale: 0.85, pbr: false, lights: 6, bloom: true, ao: false, fxaa: true, shadows: 1, shadowSize: 768, reflections: false, particles: 800, weather: 0.6, debris: 36, view: 110, grade: 'full' },
  high: { name: 'high', scale: 1, pbr: true, lights: 8, bloom: true, ao: true, fxaa: true, shadows: 2, shadowSize: 1536, reflections: false, particles: 1500, weather: 1, debris: 90, view: 170, grade: 'full' },
  ultra: { name: 'ultra', scale: 1.5, pbr: true, lights: 10, bloom: true, ao: true, fxaa: true, shadows: 2, shadowSize: 2048, reflections: true, particles: 2600, weather: 1.4, debris: 160, view: 260, grade: 'full' },
  competitive: { name: 'competitive', scale: 0.8, pbr: false, lights: 4, bloom: false, ao: false, fxaa: false, shadows: 0, shadowSize: 0, reflections: false, particles: 300, weather: 0.12, debris: 0, view: 80, grade: 'basic' },
};

/** Moves the render scale to hold a frame-time target. Works in steps because resizing targets is not free. */
export class ResolutionGovernor {
  scale = 1;
  private avg = 16;
  private cool = 1.5;
  constructor(private readonly target = 1000 / 58, readonly min = 0.5) {}
  /** Feed one frame time in milliseconds; returns true when `scale` changed. */
  sample(ms: number, dt: number): boolean {
    this.avg += (Math.min(ms, 100) - this.avg) * 0.06;
    this.cool -= dt;
    if (this.cool > 0) return false;
    let next = this.scale;
    if (this.avg > this.target * 1.18) next = Math.max(this.min, this.scale - (this.avg > this.target * 1.7 ? 0.2 : 0.1));
    else if (this.avg < this.target * 1.02) next = Math.min(1, this.scale + 0.05);
    if (Math.abs(next - this.scale) < 0.001) { this.cool = 0.5; return false; }
    // Growing waits longer than shrinking, otherwise the scale oscillates around the target.
    this.cool = next > this.scale ? 4 : 1.2;
    this.scale = next;
    return true;
  }
}
