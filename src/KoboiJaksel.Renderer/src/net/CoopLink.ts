import { HubConnectionBuilder, LogLevel, type HubConnection } from '@microsoft/signalr';
import type { GameSim } from '../combat/GameSim';
import { ReplicaSim, SnapshotWriter, type Snapshot } from './Replica';

export interface CoopOptions { url: string; room: string; token: string; host: boolean; index: number; }
/** Aim and button state of one guest, sent 25 times a second. */
type PadState = [index: number, x: number, y: number, fire: 0 | 1, pressed: 0 | 1, reload: 0 | 1, special: 0 | 1, cycle: number, dodge: 0 | 1, cover: 0 | 1];
const SNAPSHOT = 1 / 15, INPUT = 1 / 25;

/**
 * Realtime channel for online co-op. It talks to the SignalR hub straight from the render loop's side, so
 * snapshots never cross the C# interop boundary. The host simulates; guests are remote light guns.
 */
export class CoopLink {
  private readonly hub: HubConnection;
  private readonly writer: SnapshotWriter | null;
  private clock = 0;
  private readonly covers = new Map<number, boolean>();
  private readonly held = { pressed: false, reload: false, special: false, cycle: 0, dodge: false };

  constructor(private readonly o: CoopOptions, private readonly sim: GameSim) {
    this.writer = o.host ? new SnapshotWriter(sim) : null;
    if (sim instanceof ReplicaSim) sim.localIndex = o.index;
    this.hub = new HubConnectionBuilder().withUrl(o.url, { withCredentials: false }).withAutomaticReconnect().configureLogging(LogLevel.Warning).build();
    if (o.host) { this.hub.on('Input', (json: string) => this.input(JSON.parse(json) as PadState)); this.hub.on('Revive', () => sim.revive()); }
    else this.hub.on('Snapshot', (json: string) => (sim as ReplicaSim).apply(JSON.parse(json) as Snapshot));
    this.hub.onreconnected(() => this.hub.invoke('JoinStream', o.room, o.token));
  }
  async start(): Promise<void> { await this.hub.start(); await this.hub.invoke('JoinStream', this.o.room, this.o.token); }

  private input([i, x, y, fire, pressed, reload, special, cycle, dodge, cover]: PadState): void {
    const p = this.sim.players[i];
    if (!p || i === 0) return;
    p.input.x = x; p.input.y = y; p.input.fire = !!fire;
    if (pressed) p.input.pressed = true;
    if (reload) p.input.reload = true;
    if (special) p.input.special = true;
    if (cycle) p.input.cycle = cycle;
    if (dodge) this.sim.tryDodge();
    this.covers.set(i, !!cover);
  }

  update(dt: number): void {
    this.clock += dt;
    if (this.writer) {
      // Cover is a team decision: the squad ducks when at least half of it asks to.
      const votes = [...this.covers.values()].filter(Boolean).length + (this.sim.wantCover ? 1 : 0);
      this.sim.wantCover = votes > 0 && votes * 2 >= this.sim.players.length;
      if (this.clock < SNAPSHOT) return;
      this.clock = 0;
      this.send('Snapshot', JSON.stringify(this.writer.take()));
      return;
    }
    const sim = this.sim as ReplicaSim, i = sim.players[this.o.index]!.input, h = this.held;
    h.pressed ||= i.pressed; h.reload ||= i.reload; h.special ||= i.special; h.cycle ||= i.cycle; h.dodge ||= sim.wantDodge;
    i.pressed = i.reload = i.special = false; i.cycle = 0; sim.wantDodge = false;
    if (this.clock < INPUT) return;
    this.clock = 0;
    const b = (v: boolean): 0 | 1 => (v ? 1 : 0);
    this.send('Input', JSON.stringify([this.o.index, +i.x.toFixed(4), +i.y.toFixed(4), b(i.fire), b(h.pressed), b(h.reload), b(h.special), h.cycle, b(h.dodge), b(sim.wantCover)] satisfies PadState));
    Object.assign(h, { pressed: false, reload: false, special: false, cycle: 0, dodge: false });
  }
  private send(method: string, json: string): void { if (this.hub.state === 'Connected') void this.hub.send(method, this.o.room, json); }
  revive(): void { if (!this.o.host) this.send('Revive', ''); }
  async stop(): Promise<void> { await this.hub.stop(); }
}
