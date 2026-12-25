import type { PerspectiveCamera, Vector3 } from 'three';
import type { RendererSettings } from '../contracts';
export type Mood = 'explore' | 'alert' | 'combat' | 'boss' | 'victory' | 'defeat';
export interface AudioEngine {
  weapon(sound: string, player: number): void; at(name: string, p: Vector3, gain?: number): void; ui(name: string, gain?: number): void;
  mood(m: Mood): void; listen(cam: PerspectiveCamera, fear: number, timeScale: number): void;
  start(theme: string): Promise<void>; stop(): void; pause(on: boolean): void; apply(s: RendererSettings): void; dispose(): void;
}
