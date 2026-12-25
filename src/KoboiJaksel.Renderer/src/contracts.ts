/**
 * Data contracts shared with C# (KoboiJaksel.Core.Contracts).
 * C# builds a MissionConfig; the renderer interprets it and answers with GameEvents.
 * Keep the two files in step: the ContractTests project checks the JSON shape.
 */
export type Vec3 = [number, number, number];
export type Archetype = 'grunt' | 'rusher' | 'sniper' | 'tank' | 'flanker' | 'summoner' | 'teleporter' | 'flyer' | 'trickster';
export type TargetKind = 'human' | 'spirit' | 'machine' | 'beast' | 'construct';
export type AttackKind = 'gun' | 'throw' | 'melee' | 'beam' | 'curse' | 'summon' | 'steal' | 'explode';
export type Element = 'none' | 'fire' | 'shock' | 'spirit' | 'cryo' | 'blast' | 'spicy';
export type BossAttack = 'volley' | 'slam' | 'sweep' | 'beam' | 'summon' | 'charge' | 'scream' | 'rain';

export interface EnemyDef {
  id: string; name: string; model: string; rig: 'humanoid' | 'quad';
  archetype: Archetype; kind: TargetKind; attack: AttackKind;
  hp: number; speed: number; damage: number; height: number; score: number;
  hover?: number; armed?: boolean; projectile?: string; tint?: string; minion?: string;
}

export interface WeakPointDef { bone: string; at: Vec3; radius: number; }
export interface BossPhaseDef {
  name: string; share: number; attacks: BossAttack[]; weakPoints: WeakPointDef[];
  open: number; tempo: number; model?: string; minions?: string[]; projectile?: string;
}
export interface BossDef {
  id: string; name: string; title: string; model: string; rig: 'humanoid' | 'quad'; kind: TargetKind;
  hp: number; height: number; distance: number; hover?: number; damage: number; score: number;
  phases: BossPhaseDef[]; finisher: boolean; intro: string; defeat: string;
}

export interface SpawnSocket { id: string; at: Vec3; cover?: 'low' | 'left' | 'right'; entry: 'walk' | 'rise' | 'drop' | 'fly' | 'fade'; }

export interface SpawnEntry { type: string; spawn: string; delay?: number; }
export type EncounterType = 'enemy_wave' | 'environment_event' | 'boss' | 'duel' | 'scare' | 'bonus' | 'branch' | 'dialogue';
export interface EncounterDef {
  time: number; type: EncounterType;
  enemies?: SpawnEntry[]; props?: SpawnEntry[]; civilians?: SpawnEntry[]; pickups?: SpawnEntry[];
  event?: string; bossId?: string; enemy?: string; line?: string; maxActive?: number; branch?: string;
  options?: { id: string; label: string; rail: string }[];
  duration?: number;
}
export interface RailDef { id: string; duration: number; eyeHeight: number; points: Vec3[]; }
export interface LevelDef {
  id: string; number: number; name: string; chapter: number; environment: string; railPath: string;
  difficulty: string; music: string; horror: number; collectible?: { id: string; spawn: string; time: number };
  encounters: EncounterDef[];
}

export interface KitScatter {
  kit: string; every: number; offset: number; jitter?: number; side?: 'both' | 'left' | 'right';
  scale?: [number, number]; turn?: number; y?: number; from?: number; to?: number; tint?: string;
}
export interface EnvironmentDef {
  id: string; layout: 'street' | 'interior' | 'open' | 'water' | 'tunnel';
  sky: { top: string; horizon: string; glow: string; sun: Vec3; sunColor: string; sunPower: number; ambient: number; stars?: boolean; moon?: boolean };
  fog: { color: string; near: number; far: number };
  ground: { type: string; color: string; accent: string; wet: number; width: number };
  shoulder?: { color: string; type: string };
  room?: { width: number; height: number; wall: string; ceiling: string; trim: string };
  weather: string; cover: string;
  scatter: KitScatter[];
  landmarks: { kit: string; at: number; offset: Vec3; scale: number; turn?: number }[];
  lamps: { color: string; every: number; offset: number; height: number; power: number };
  grade: { tint: string; contrast: number; saturation: number };
}

export interface WeaponStats {
  id: string; name: string; model: string; element: Element; damage: number; fireRate: number; magazine: number;
  reload: number; spread: number; pellets: number; automatic: boolean; crit: number;
  splash?: number; chain?: number; sound: string;
}
export interface PlayerConfig {
  character: string; special: 'jaksel_mode' | 'cabe_rawit_barrage' | 'jurus_anti_rusuh' | 'tujuh_penjuru';
  maxHealth: number; headshotBonus: number; spiritBonus: number; fearResist: number; coverBonus: number;
  weapons: WeaponStats[];
  /** Weapon finish as #rrggbb. */
  finish?: string;
}
export interface DifficultySettings {
  enemyDamage: number; enemyAccuracy: number; enemyHealth: number; telegraph: number; attackers: number;
}
export interface MissionConfig {
  missionId: string; mode: string; seed: number; language: 'id' | 'en';
  level: LevelDef; rails: Record<string, RailDef>; environment: EnvironmentDef; spawns: Record<string, SpawnSocket>;
  enemies: Record<string, EnemyDef>; bosses: Record<string, BossDef>;
  players: PlayerConfig[]; difficulty: DifficultySettings; mutators: string[];
  survivalPool?: string[]; autopilot?: boolean;
  /** Seconds along the rail to start at. Boss Rush uses it to begin at the arena. */
  startTime?: number;
}

/** Flat on purpose: cheap to serialise and easy to source-generate in C#. */
export interface GameEvent { type: string; player: number; id?: string; zone?: string; value?: number; extra?: number; flag?: boolean; }
export interface PlayerVitals { ammo: number; magazine: number; weapon: string; special: number; reloading: boolean; specialActive: boolean; }
export interface Vitals {
  health: number; maxHealth: number; cover: number; inCover: boolean; fear: number; progress: number; state: string;
  players: PlayerVitals[]; boss?: { id: string; health: number; phase: number; phases: number; open: boolean }; time: number;
}
export interface FrameBatch { events: GameEvent[]; vitals: Vitals; }

export interface RendererSettings {
  quality: 'low' | 'medium' | 'high' | 'ultra' | 'competitive'; dynamicResolution: boolean; forceWebGL: boolean;
  master: number; music: number; sfx: number; voice: number; shake: number; flashes: boolean; sensitivity: number;
  aimAssist: number; crosshair: string; subtitles: boolean; calibration?: number[]; showFps: boolean;
}
