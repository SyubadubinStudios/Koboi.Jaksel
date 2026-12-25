import type { Vector3 } from 'three';
import type { BossAttack, Element, GameEvent } from '../contracts';
import type { Boss } from '../enemies/Boss';
import type { Enemy } from '../enemies/Enemy';
import type { ZoneName } from './HitTest';

export type PropType = 'gas_melon' | 'gerobak_bakso' | 'telolet_bus' | 'crate' | 'glass' | 'atm' | 'lamp';
export interface Prop { uid: number; type: PropType; pos: Vector3; yaw: number; r: number; hp: number; broken: boolean; }
export interface Civilian { uid: number; type: string; pos: Vector3; yaw: number; state: 'panic' | 'saved' | 'hit'; time: number; }
export interface Pickup { uid: number; type: 'coffee' | 'coin' | 'ice_tea' | 'collectible'; id?: string; pos: Vector3; life: number; }
export interface Projectile {
  uid: number; kind: string; from: Vector3; to: Vector3; pos: Vector3; t: number; duration: number; arc: number;
  damage: number; r: number; dead: boolean; owner: number;
}

/** Everything the presentation layer reacts to. `game` events are forwarded to C#; the rest stay in the renderer. */
export type SimEvent =
  | { type: 'game'; event: GameEvent }
  | { type: 'shot'; player: number; from: Vector3; to: Vector3; weapon: string; element: Element; sound: string; normal?: Vector3; surface: 'flesh' | 'world' | 'prop' | 'armor' | 'air' }
  | { type: 'hit'; player: number; at: Vector3; zone: ZoneName; amount: number; crit: boolean; element: Element; weak: boolean }
  | { type: 'spawn'; enemy: Enemy } | { type: 'enemy_aim'; enemy: Enemy } | { type: 'enemy_rush'; enemy: Enemy }
  | { type: 'enemy_fire'; enemy: Enemy; at: Vector3; hit: boolean } | { type: 'enemy_strike'; enemy: Enemy; hit: boolean }
  | { type: 'enemy_down'; enemy: Enemy; zone: ZoneName; element: Element } | { type: 'disarm'; enemy: Enemy }
  | { type: 'teleport'; at: Vector3; to: Vector3 }
  | { type: 'explosion'; at: Vector3; radius: number; element: Element } | { type: 'chain'; from: Vector3; to: Vector3 }
  | { type: 'projectile'; projectile: Projectile } | { type: 'projectile_down'; projectile: Projectile }
  | { type: 'prop_broken'; prop: Prop } | { type: 'telolet'; at: Vector3 } | { type: 'pickup'; pickup: Pickup }
  | { type: 'civilian'; civilian: Civilian }
  | { type: 'player_hurt'; amount: number } | { type: 'blocked' } | { type: 'dodged' } | { type: 'reload'; player: number; seconds: number }
  | { type: 'reloaded'; player: number } | { type: 'empty'; player: number } | { type: 'weapon'; player: number; weapon: string }
  | { type: 'special'; player: number; kind: string; seconds: number } | { type: 'special_end'; player: number }
  | { type: 'boss_intro'; boss: Boss } | { type: 'boss_windup'; attack: BossAttack; counter: 'shoot' | 'dodge' | 'cover'; seconds: number }
  | { type: 'boss_attack'; attack: BossAttack } | { type: 'boss_interrupted' } | { type: 'boss_phase'; boss: Boss; phase: number }
  | { type: 'boss_down'; boss: Boss; perfect: boolean } | { type: 'finisher_start'; count: number } | { type: 'finisher_mark'; index: number; left: number } | { type: 'finisher_failed' }
  | { type: 'environment'; event: string; seconds: number; counter: 'dodge' | 'cover' | 'none' } | { type: 'environment_impact'; event: string }
  | { type: 'scare'; kind: string } | { type: 'duel_start'; enemy: Enemy } | { type: 'duel_draw' } | { type: 'duel_end'; won: boolean; ms: number }
  | { type: 'branch_start'; options: { id: string; label: string }[] } | { type: 'branch_end'; id: string }
  | { type: 'line'; key: string } | { type: 'music'; mood: 'explore' | 'alert' | 'combat' | 'boss' | 'victory' | 'defeat' }
  | { type: 'cover_broken' } | { type: 'state'; state: string };
