import { Vector3 } from 'three';
import { RailPath, type RailFrame } from '../camera/RailPath';
import type { MissionConfig } from '../contracts';
import { Rng } from '../engine/Rng';
import { clamp, smooth } from '../engine/math';

export interface KitSize { halfX: number; halfZ: number; height: number; }
export interface Placed { kit: string; pos: Vector3; yaw: number; scale: number; /** Sinks away before the camera reaches it. */ temp?: boolean; tint?: string; }
export interface LampSpot { pos: Vector3; power: number; }

/** Vehicles and boats line up with the road; everything else turns to face it. */
const ALONG = new Set(['car', 'angkot', 'bus_tj', 'truck', 'boat', 'jukung', 'mrt_train', 'becak', 'mine_truck']);
/** Kits that already look like a light source, so no extra lamp posts are needed. */
const LAMP_KITS = new Set(['street_lamp', 'lampion_pole', 'torch', 'lantern_java']);
/** Traffic is not a fleet: repaint vehicles that share one model. */
const PAINT: Record<string, readonly string[]> = { car: ['#ffffff', '#a8adb6', '#3a3f4a', '#8a1c22', '#1f3a78', '#d8a21f', '#5f6b52', '#c9c2b2'], container: ['#ffffff', '#5a9ad8', '#6ac48a', '#e8b84a'], crate_stack: ['#ffffff', '#d8c8a8'] };
const COVER_HEIGHT = 1.15;
export const LEAD_IN = 24, LEAD_OUT = 150;

/** Rail frame that keeps going straight before the start and past the end. */
export function frameAt(path: RailPath, s: number): RailFrame {
  const f = path.frame(clamp(s / path.length, 0, 1));
  const over = s < 0 ? s : s > path.length ? s - path.length : 0;
  if (over) f.pos.addScaledVector(f.fwd, over);
  return f;
}

/** Gentle terrain away from the road. Zero near the rail, so gameplay stays on flat ground. */
export function terrain(config: MissionConfig, x: number, s: number): number {
  const env = config.environment;
  if (env.layout !== 'open') return 0;
  const edge = Math.abs(x) - env.ground.width / 2 - 2.5;
  if (edge <= 0) return 0;
  const k = x < 0 ? 1.7 : 0;
  return smooth(edge / 22) * (1.5 + Math.sin(s * 0.043 + k) * 1.1 + Math.sin(s * 0.017 + k * 2.3 + x * 0.05) * 1.6);
}

/** Frames where the camera stops to fight; the space in front of them must stay clear. */
export function holdFrames(config: MissionConfig, path: RailPath): RailFrame[] {
  const list = config.level.encounters.filter((e) => ['enemy_wave', 'bonus', 'boss', 'duel', 'branch'].includes(e.type)).map((e) => path.frame(Math.min(1, e.time / path.duration)));
  if (config.survivalPool?.length) list.push(path.frame(0));
  return list;
}

const v = new Vector3();
/** Does a kit of half-size `half` at `p` block the arena in front of a hold frame? */
export function blocksArena(f: RailFrame, p: Vector3, half: number): boolean {
  v.copy(p).sub(f.pos);
  const x = Math.abs(v.dot(f.right)), z = v.dot(f.fwd);
  return x - half < 6.9 && z > 1.5 - half && z < 18 + half;
}

export function placeKits(config: MissionConfig, path: RailPath, size: (kit: string) => KitSize): { kits: Placed[]; lamps: LampSpot[] } {
  const env = config.environment, rng = new Rng(config.level.number * 7919 + 13), kits: Placed[] = [], lamps: LampSpot[] = [];
  const holds = holdFrames(config, path), L = path.length;
  const track = Array.from({ length: Math.ceil(L / 2) + 1 }, (_, i) => path.point(Math.min(1, (i * 2) / L)));
  const paint = (kit: string) => (PAINT[kit] ? { tint: rng.pick(PAINT[kit]!) } : {});
  const nearTrack = (p: Vector3, r: number) => track.some((q) => (q.x - p.x) ** 2 + (q.z - p.z) ** 2 < r * r);

  for (const k of env.scatter) {
    const z = size(k.kit), along = ALONG.has(k.kit);
    const sides = k.side === 'left' ? [-1] : k.side === 'right' ? [1] : [-1, 1];
    for (let s = (k.from ?? 0) * L - 6 + rng.range(0, k.every * 0.5); s < Math.min(1.6, k.to ?? 9) * L + 90 && s < L + 110; s += k.every) for (const side of sides) {
      const scale = k.scale ? rng.range(k.scale[0], k.scale[1]) : 1;
      const jitter = k.jitter ?? 0, x = k.offset === 0 ? 0 : side * (k.offset + rng.range(-jitter, jitter)), q = s + rng.range(-jitter, jitter);
      const f = frameAt(path, q), pos = RailPath.place(f, x, (k.y ?? 0) + terrain(config, x, q), 0);
      if (x !== 0) {
        const reach = (along ? z.halfX : z.halfZ) * scale, wide = Math.max(z.halfX, z.halfZ) * scale;
        if (nearTrack(pos, reach + 3) || holds.some((h) => blocksArena(h, pos, reach + (along ? 0 : 0.2)) && Math.abs(x) - wide < 9)) continue;
      }
      const face = Math.atan2(-f.right.x * side, -f.right.z * side), road = Math.atan2(f.fwd.x, f.fwd.z) + (side < 0 ? Math.PI : 0);
      kits.push({ kit: k.kit, pos, yaw: (x === 0 ? Math.atan2(-f.fwd.x, -f.fwd.z) : along ? road : face) + rng.range(-1, 1) * (k.turn ?? 0), scale, ...paint(k.kit) });
    }
  }
  for (const m of env.landmarks) {
    const f = frameAt(path, m.at * L), p = RailPath.place(f, m.offset[0], m.offset[1], m.offset[2]);
    kits.push({ kit: m.kit, pos: p, yaw: Math.atan2(f.pos.x - p.x, f.pos.z - p.z) + (m.turn ?? 0), scale: m.scale });
  }

  // Cover and rooftop scaffolds exactly where this level's enemies will stand.
  const cover = size(env.cover), side = env.cover === 'boat' || env.cover === 'jukung', lengthwise = env.cover === 'car' || env.cover === 'becak';
  const cs = clamp(COVER_HEIGHT / cover.height, 0.5, 1.35);
  for (const e of config.level.encounters) {
    if (!e.enemies) continue;
    const f = path.frame(Math.min(1, e.time / path.duration));
    for (const id of new Set(e.enemies.map((x) => x.spawn))) {
      const socket = config.spawns[id];
      if (!socket) continue;
      const [x, y, z] = socket.at, yaw = Math.atan2(-f.fwd.x, -f.fwd.z);
      if (y > 3 && socket.entry === 'drop') kits.push({ kit: 'platform', pos: RailPath.place(f, x, 0, z), yaw, scale: 1 });
      if (socket.cover) {
        const depth = lengthwise ? cover.halfZ * cs + 0.35 : (side ? cover.halfX : cover.halfZ) * cs + 0.45;
        kits.push({ kit: env.cover, pos: RailPath.place(f, x, 0, z - depth), yaw: yaw + (side ? Math.PI / 2 : lengthwise && x > 0 ? Math.PI : 0) + rng.range(-0.08, 0.08), scale: cs, ...paint(env.cover), temp: Math.abs(x) < 2.6 + (side ? cover.halfZ : cover.halfX) * cs });
      }
    }
  }

  const posts = env.lamps.height >= 3 && !env.room && !env.scatter.some((k) => LAMP_KITS.has(k.kit));
  for (let s = 4; s < L + 80; s += env.lamps.every) for (const sd of [-1, 1]) {
    const f = frameAt(path, s + (sd > 0 ? env.lamps.every * 0.5 : 0)), pos = RailPath.place(f, sd * env.lamps.offset, env.lamps.height, 0);
    lamps.push({ pos, power: env.lamps.power });
    if (posts) kits.push({ kit: 'street_lamp', pos: RailPath.place(f, sd * env.lamps.offset, 0, 0), yaw: Math.atan2(f.fwd.x, f.fwd.z), scale: env.lamps.height / 4.2 });
  }
  return { kits, lamps };
}
