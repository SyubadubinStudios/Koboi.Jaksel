import { Vector3 } from 'three';
import { RailPath, type RailFrame } from '../camera/RailPath';
import type { EncounterDef, SpawnEntry } from '../contracts';
import { Boss } from '../enemies/Boss';
import type { Enemy } from '../enemies/Enemy';
import type { GameSim } from './GameSim';

/** Scripted set pieces: how long they build up and what the player must do. */
export const SET_PIECES: Record<string, { seconds: number; counter: 'dodge' | 'cover' | 'none'; damage: number }> = {
  bus_crash: { seconds: 2.6, counter: 'dodge', damage: 22 }, statue_fall: { seconds: 2.6, counter: 'dodge', damage: 22 },
  ferris_wheel: { seconds: 3.2, counter: 'dodge', damage: 24 }, container_drop: { seconds: 2.4, counter: 'dodge', damage: 22 },
  train_pass: { seconds: 2.8, counter: 'cover', damage: 24 }, wave_surge: { seconds: 2.8, counter: 'cover', damage: 20 },
  quake: { seconds: 2.2, counter: 'cover', damage: 14 }, lightning: { seconds: 1.8, counter: 'cover', damage: 16 },
  blackout: { seconds: 4, counter: 'none', damage: 0 }, glitch: { seconds: 4, counter: 'none', damage: 0 },
};
const INTRO = 3.2, WAVE_LIMIT = 55, DUEL_WINDOW = 0.95;

interface Pending { entry: SpawnEntry; at: number; }

/** Reads the level's encounter list, locks the rail while a fight is on and decides when the level ends. */
export class Director {
  frame: RailFrame;
  choice: { id: string; label: string; rail: string; pos: Vector3 }[] | null = null;
  duel: { enemy: Enemy; draw: number; time: number; drawn: boolean; resolved: boolean } | null = null;
  private index = 0;
  private current: EncounterDef | null = null;
  private pending: Pending[] = [];
  private elapsed = 0;
  private branch = '';
  private event: { id: string; left: number; fired: boolean } | null = null;
  private intro = INTRO;
  private outro = 0;
  private wave = 0;
  private collectibleDone = false;
  private readonly list: EncounterDef[];

  constructor(private readonly sim: GameSim) {
    this.list = [...sim.config.level.encounters].sort((a, b) => a.time - b.time);
    this.frame = sim.rail.frame();
  }

  get progress(): number { return this.list.length ? Math.min(1, (this.index + (this.current ? -0.5 : 0)) / this.list.length) : this.sim.rail.u; }
  get waveNumber(): number { return this.wave; }
  get currentType(): string { return this.current?.type ?? ''; }

  update(dt: number): void {
    const s = this.sim;
    if (this.intro > 0) {
      this.intro -= dt;
      if (this.intro <= 0) { s.state = 'run'; s.emit({ type: 'state', state: 'run' }); }
      return;
    }
    if (this.outro > 0) {
      this.outro -= dt;
      if (this.outro <= 0) this.finish();
      return;
    }
    const col = s.config.level.collectible;
    if (col && !this.collectibleDone && s.rail.time >= col.time) {
      this.collectibleDone = true;
      const f = s.rail.path.frame(Math.min(1, s.rail.u + 14 / s.rail.path.length)), at = s.config.spawns[col.spawn]?.at ?? [3, 2, 0];
      s.addPickup('collectible', RailPath.place(f, at[0], at[1] + 1.4, 0), col.id);
    }
    if (this.event) this.updateEvent(dt);
    if (this.current) { this.updateCurrent(dt); return; }
    if (s.config.survivalPool?.length) { this.nextSurvivalWave(); return; }
    const next = this.list[this.index];
    if (!next) {
      if (s.rail.u >= 0.995 || s.boss) this.beginOutro();
      return;
    }
    if (next.branch && next.branch !== this.branch) { this.index++; return; }
    if (s.rail.time >= next.time || s.rail.u >= 0.999) { this.index++; this.begin(next); }
  }

  private begin(e: EncounterDef): void {
    const s = this.sim;
    this.frame = s.rail.frame();
    this.elapsed = 0;
    if (e.line) s.emit({ type: 'line', key: e.line });
    for (const p of e.props ?? []) s.addProp(p);
    for (const c of e.civilians ?? []) s.addCivilian(c);
    for (const k of e.pickups ?? []) { const at = s.config.spawns[k.spawn]?.at; if (at) s.addPickup(k.type as 'coffee', RailPath.place(this.frame, at[0], at[1] + 1.2, at[2])); }
    switch (e.type) {
      case 'enemy_wave': case 'bonus':
        this.current = e;
        this.pending = (e.enemies ?? []).map((entry) => ({ entry, at: entry.delay ?? 0 }));
        s.rail.locked = true;
        s.emit({ type: 'music', mood: 'combat' });
        s.game('wave_start', 0, { value: this.index });
        break;
      case 'boss': {
        const def = s.config.bosses[e.bossId ?? ''];
        if (!def) break;
        this.current = e;
        s.rail.locked = true;
        s.boss = new Boss(def, this.frame, s.difficulty.enemyHealth * (s.has('one_shot') ? 0.05 : 1));
        s.rail.lookAt(new Vector3(s.boss.pos.x, s.boss.pos.y + def.height * 0.45, s.boss.pos.z));
        s.emit({ type: 'boss_intro', boss: s.boss });
        s.emit({ type: 'music', mood: 'boss' });
        s.game('boss_start', 0, { id: def.id });
        break;
      }
      case 'duel': {
        this.current = e;
        s.rail.locked = true;
        const enemy = s.spawn(e.enemy ?? 'street_thug', 'center_mid');
        if (!enemy) { this.current = null; s.rail.locked = false; break; }
        this.duel = { enemy, draw: s.rng.range(2.6, 4.8), time: 0, drawn: false, resolved: false };
        s.emit({ type: 'duel_start', enemy });
        break;
      }
      case 'branch': {
        this.current = e;
        s.rail.locked = true;
        this.choice = (e.options ?? []).map((o, i) => ({ ...o, pos: RailPath.place(this.frame, i === 0 ? -3.4 : 3.4, 2.4, 9) }));
        s.emit({ type: 'branch_start', options: this.choice.map(({ id, label }) => ({ id, label })) });
        break;
      }
      case 'environment_event': {
        const id = e.event ?? 'quake', piece = SET_PIECES[id] ?? SET_PIECES['quake']!;
        this.event = { id, left: s.telegraph(piece.seconds), fired: false };
        s.emit({ type: 'environment', event: id, seconds: this.event.left, counter: piece.counter });
        break;
      }
      case 'scare': s.addFear(0.3); s.emit({ type: 'scare', kind: e.event ?? 'apparition' }); s.game('scare'); break;
      case 'dialogue': break;
    }
  }

  private updateEvent(dt: number): void {
    const ev = this.event!, piece = SET_PIECES[ev.id] ?? SET_PIECES['quake']!;
    ev.left -= dt;
    if (ev.left > 0) return;
    this.event = null;
    this.sim.emit({ type: 'environment_impact', event: ev.id });
    if (piece.counter !== 'none') this.sim.hurt(piece.damage, piece.counter);
  }

  private updateCurrent(dt: number): void {
    const s = this.sim, e = this.current!;
    this.elapsed += dt;
    if (e.type === 'boss') { if (!s.boss?.alive) this.end(); return; }
    if (e.type === 'duel') { this.updateDuel(dt); return; }
    if (e.type === 'branch') { if (this.elapsed > 7 && this.choice?.[0]) this.choose(this.choice[0].id); return; }
    const alive = s.enemies.reduce((n, x) => n + (x.alive ? 1 : 0), 0);
    const cap = e.maxActive ?? 5;
    let room = cap - alive;
    for (let i = 0; i < this.pending.length && room > 0;) {
      const p = this.pending[i]!;
      if (this.elapsed < p.at && alive > 0) { i++; continue; }
      this.pending.splice(i, 1);
      s.spawn(p.entry.type, p.entry.spawn);
      room--;
    }
    const over = e.duration !== undefined && this.elapsed > e.duration;
    if ((this.pending.length === 0 && alive === 0 && this.elapsed > 0.5) || over || this.elapsed > WAVE_LIMIT) {
      if (over || this.elapsed > WAVE_LIMIT) for (const x of s.enemies) if (x.alive) { x.interrupt(s, 0.1); x.removed = true; }
      this.end();
    }
  }

  private updateDuel(dt: number): void {
    const s = this.sim, d = this.duel!;
    d.time += dt;
    if (d.resolved) { if (d.time > 1.4) { this.duel = null; this.end(); } return; }
    d.enemy.interrupt(s, 1);
    if (!d.drawn && d.time >= d.draw) { d.drawn = true; s.emit({ type: 'duel_draw' }); }
    if (d.drawn && d.time > d.draw + DUEL_WINDOW * s.difficulty.telegraph) this.resolveDuel(false);
  }

  /** A shot landed on the duellist. Early shots are fouls. Returns true when the shot counts. */
  duelHit(): boolean {
    const d = this.duel;
    if (!d || d.resolved) return true;
    this.resolveDuel(d.drawn);
    return d.drawn;
  }

  private resolveDuel(won: boolean): void {
    const s = this.sim, d = this.duel!;
    const ms = Math.max(0, Math.round((d.time - d.draw) * 1000));
    d.resolved = true; d.time = 0;
    s.emit({ type: 'duel_end', won, ms });
    s.game('duel', 0, { value: ms, flag: won, id: d.enemy.def.id });
    if (won) s.defeat(d.enemy, 'body', 0);
    else { s.hurt(25, 'cover'); d.enemy.removed = true; }
  }

  choose(id: string): void {
    const s = this.sim, o = this.choice?.find((c) => c.id === id);
    if (!o) return;
    this.choice = null;
    this.branch = id;
    const rail = s.rails[o.rail];
    if (rail) s.rail.branchTo(rail);
    s.emit({ type: 'branch_end', id });
    s.game('branch', 0, { id });
    this.end();
  }

  private end(): void {
    const s = this.sim, type = this.current?.type;
    this.current = null;
    s.rail.lookAt(null);
    if (type !== 'branch') { s.rescueAll(); s.game('wave_clear', 0, { value: this.index }); }
    if (type === 'boss' && !this.list.slice(this.index).some((x) => x.type === 'boss')) { this.beginOutro(); return; }
    if (type === 'boss') s.health = Math.min(s.maxHealth, s.health + s.maxHealth * 0.35);
    s.rail.locked = false;
    s.emit({ type: 'music', mood: this.list[this.index] ? 'alert' : 'explore' });
  }

  private nextSurvivalWave(): void {
    const s = this.sim, pool = s.config.survivalPool!;
    this.wave++;
    const n = Math.min(14, 2 + Math.ceil(this.wave * 0.7)), unlocked = Math.min(pool.length, 2 + Math.floor(this.wave / 2));
    const sockets = ['left_near', 'right_near', 'left_far', 'right_far', 'center_far', 'car_left', 'car_right', 'air_left', 'air_right', 'center_mid'];
    const enemies = Array.from({ length: n }, (_, i) => ({ type: pool[s.rng.int(0, unlocked - 1)]!, spawn: s.rng.pick(sockets), delay: i * 1.1 }));
    s.difficulty = { ...s.difficulty, enemyHealth: s.difficulty.enemyHealth * 1.04, telegraph: Math.max(0.5, s.difficulty.telegraph * 0.985) };
    s.maxAttackers = Math.min(5, s.config.difficulty.attackers + Math.floor(this.wave / 4));
    s.game('survival_wave', 0, { value: this.wave });
    this.begin({ time: 0, type: 'enemy_wave', enemies, maxActive: Math.min(8, 4 + Math.floor(this.wave / 3)), ...(this.wave % 2 === 0 ? { pickups: [{ type: 'coffee', spawn: 'center_mid' }] } : {}), props: this.wave % 2 ? [{ type: 'gas_melon', spawn: 'center_far' }] : [] });
  }

  private beginOutro(): void { if (this.outro > 0) return; this.outro = 3.2; this.sim.emit({ type: 'music', mood: 'victory' }); }

  private finish(): void {
    const s = this.sim;
    s.state = 'complete';
    s.emit({ type: 'state', state: 'complete' });
    s.game('level_complete', 0, { id: s.config.level.id, value: Math.round(s.clock), extra: Math.round((100 * s.health) / s.maxHealth) });
  }
}
