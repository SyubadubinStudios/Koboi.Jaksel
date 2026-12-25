import { Color } from 'three';
import { WebGPURenderer } from 'three/webgpu';
import { AudioMixer } from './audio/AudioMixer';
import { Autopilot } from './combat/Autopilot';
import { GameSim } from './combat/GameSim';
import type { SimEvent } from './combat/SimEvents';
import type { DifficultySettings, FrameBatch, GameEvent, MissionConfig, RendererSettings } from './contracts';
import { Overlay } from './effects/Overlay';
import { Assets } from './engine/Assets';
import { QUALITY, ResolutionGovernor } from './engine/Quality';
import { Input } from './input/Input';
import { CoopLink, type CoopOptions } from './net/CoopLink';
import { MissionScene } from './scenes/MissionScene';
import { PreviewScene } from './scenes/PreviewScene';
import { ReplicaSim } from './net/Replica';

/** Implemented by the .NET object reference that Blazor passes in. */
export interface Host { invokeMethodAsync(method: string, ...args: unknown[]): Promise<unknown>; }
const BATCH_MS = 66;

export const DEFAULTS: RendererSettings = {
  quality: 'medium', dynamicResolution: true, forceWebGL: false, master: 0.8, music: 0.6, sfx: 0.9, voice: 0.9, shake: 0.8, flashes: true,
  sensitivity: 1, aimAssist: 0.5, crosshair: 'classic', subtitles: true, showFps: false,
};

/** Events the HUD shows as text. The scene and audio already reacted to them on their own. */
function forHud(e: SimEvent): GameEvent | null {
  switch (e.type) {
    case 'game': return e.event;
    case 'line': return { type: 'ui_line', player: 0, id: e.key };
    case 'boss_windup': return { type: 'ui_warning', player: 0, id: e.counter, zone: e.attack, value: e.seconds };
    case 'environment': return { type: 'ui_warning', player: 0, id: e.counter, zone: e.event, value: e.seconds };
    case 'boss_phase': return { type: 'ui_phase', player: 0, id: e.boss.def.id, value: e.phase };
    case 'finisher_start': return { type: 'ui_finisher', player: 0, value: e.count };
    case 'finisher_failed': return { type: 'ui_finisher_end', player: 0, flag: false };
    case 'duel_start': return { type: 'ui_duel', player: 0, id: 'wait' };
    case 'duel_draw': return { type: 'ui_duel', player: 0, id: 'draw' };
    case 'duel_end': return { type: 'ui_duel', player: 0, id: e.won ? 'won' : 'lost', value: e.ms };
    case 'branch_start': return { type: 'ui_branch', player: 0, flag: true };
    case 'branch_end': return { type: 'ui_branch', player: 0, flag: false, id: e.id };
    case 'special': return { type: 'ui_special', player: e.player, id: e.kind, value: e.seconds };
    case 'state': return { type: 'ui_state', player: 0, id: e.state };
    default: return null;
  }
}

export class Koboi {
  private readonly canvas = document.createElement('canvas');
  private renderer!: WebGPURenderer;
  private readonly assets: Assets;
  private readonly audio: AudioMixer;
  private governor = new ResolutionGovernor();
  private sim: GameSim | null = null;
  private view: MissionScene | null = null;
  private input: Input | null = null;
  private overlay: Overlay | null = null;
  private pilot: Autopilot | null = null;
  private preview: PreviewScene | null = null;
  private link: CoopLink | null = null;
  private raf = 0; private last = 0; private paused = false; private batchAt = 0; private token = 0;
  private events: GameEvent[] = [];
  private readonly resize: ResizeObserver;
  private frames = 0; private fpsAt = 0; private fps = 0; private lastVitals = '';
  /** Test hook: speeds the simulation up without touching its logic. */
  speed = 1;

  private constructor(private readonly host: HTMLElement, private readonly net: Host, private settings: RendererSettings, base: string) {
    this.assets = new Assets(base);
    this.audio = new AudioMixer(settings, `${base}/voice`);
    this.canvas.className = 'kj-canvas';
    Object.assign(this.canvas.style, { position: 'absolute', inset: '0', width: '100%', height: '100%', display: 'block', touchAction: 'none' });
    host.prepend(this.canvas);
    this.resize = new ResizeObserver(() => this.fit());
  }

  static async create(host: HTMLElement, net: Host, settingsJson: string, base: string): Promise<Koboi> {
    const g = new Koboi(host, net, { ...DEFAULTS, ...(JSON.parse(settingsJson) as Partial<RendererSettings>) }, base);
    await g.boot();
    return g;
  }

  private async boot(): Promise<void> {
    const make = async (forceWebGL: boolean): Promise<WebGPURenderer> => {
      const r = new WebGPURenderer({ canvas: this.canvas, antialias: false, alpha: true, powerPreference: 'high-performance', forceWebGL });
      await r.init();
      return r;
    };
    try { this.renderer = await make(this.settings.forceWebGL || !('gpu' in navigator)); }
    catch (e) { console.warn('WebGPU failed to start, using WebGL2', e); this.renderer = await make(true); }
    this.renderer.setClearColor(new Color(0), 0);
    this.renderer.info.autoReset = false; // several passes per frame: count them together
    this.resize.observe(this.host);
    this.fit();
  }

  get backend(): string { return (this.renderer.backend as { isWebGPUBackend?: boolean }).isWebGPUBackend ? 'webgpu' : 'webgl2'; }
  private get quality() { return QUALITY[this.settings.quality]; }

  private fit(): void {
    const w = Math.max(2, this.host.clientWidth), h = Math.max(2, this.host.clientHeight);
    // The turntable has no post effects to smooth its edges, and one model is cheap to draw at double size.
    this.renderer.setPixelRatio(this.preview ? 2 : Math.min(window.devicePixelRatio || 1, this.quality.scale >= 1.4 ? 2 : 1) * this.quality.scale * this.governor.scale);
    this.renderer.setSize(w, h, false);
    this.overlay?.resize(w, h);
    for (const c of [this.sim?.rail.camera, this.preview?.camera]) if (c) { c.aspect = w / h; c.updateProjectionMatrix(); }
  }

  // ---------------------------------------------------------------- missions
  async startMission(configJson: string, coop?: string): Promise<void> {
    const token = ++this.token;
    this.stop();
    const config = JSON.parse(configJson) as MissionConfig, options = coop ? (JSON.parse(coop) as CoopOptions) : null;
    await this.assets.load((d, n) => void this.net.invokeMethodAsync('OnProgress', (d / n) * 0.6));
    if (token !== this.token) return;
    this.canvas.style.visibility = 'visible';
    this.renderer.shadowMap.enabled = this.quality.shadows > 0;
    const sim = (this.sim = options && !options.host ? new ReplicaSim(config) : new GameSim(config));
    this.overlay = new Overlay(this.host, config.players.length, this.settings.crosshair);
    this.fit();
    sim.on((e) => { const h = forHud(e); if (h) this.events.push(h); if (e.type === 'player_hurt') this.input?.rumble(0.7, 160); if (e.type === 'shot' && e.weapon) this.input?.rumble(0.25, 60); });
    const view = (this.view = new MissionScene(this.renderer, this.assets, sim, this.quality, this.settings, this.overlay, this.audio, options ? options.index : null));
    await Promise.all([view.load(), this.audio.start(config.level.music)]);
    if (token !== this.token) { view.dispose(); return; }
    if (options) { this.link = new CoopLink(options, sim); await this.link.start(); }
    if (config.autopilot) this.pilot = new Autopilot(sim, 0.85);
    else { this.input = new Input(this.host, sim, this.settings, config.players.length === 1 || !!options, options?.index ?? 0); this.input.onPause = () => void this.net.invokeMethodAsync('OnPauseRequested'); }
    this.host.style.cursor = 'none';
    await this.net.invokeMethodAsync('OnProgress', 1);
    this.paused = false; this.batchAt = 0; this.lastVitals = '';
    sim.start();
    this.loop();
  }

  private loop(): void {
    cancelAnimationFrame(this.raf);
    this.last = performance.now();
    const tick = (now: number) => {
      this.raf = requestAnimationFrame(tick);
      const ms = now - this.last, dt = Math.min(ms / 1000, 0.1);
      this.last = now;
      this.count(now);
      if (this.preview) { this.preview.update(dt); this.preview.render(); return; }
      if (!this.sim || !this.view) return;
      if (!this.paused) this.step(dt);
      if (this.settings.dynamicResolution && !document.hidden && this.governor.sample(ms, dt)) this.fit();
    };
    this.raf = requestAnimationFrame(tick);
  }

  private step(dt: number): void {
    const sim = this.sim!, view = this.view!;
    view.settle();
    for (let i = 0; i < this.speed; i++) { this.input?.update(dt); this.pilot?.update(dt); this.link?.update(dt); sim.update(dt); }
    view.update(dt);
    this.renderer.info.reset();
    view.render();
    this.batchAt += dt * 1000;
    if (this.batchAt >= BATCH_MS || this.events.some((e) => e.type === 'level_complete' || e.type === 'player_down')) this.flush();
  }

  /** One batched interop call roughly 15 times a second: events plus HUD numbers, never transforms. */
  private flush(): void {
    this.batchAt = 0;
    const vitals = this.sim!.vitals(), events = this.events;
    vitals.time = Math.round(vitals.time * 10) / 10; vitals.fear = Math.round(vitals.fear * 50) / 50; vitals.progress = Math.round(vitals.progress * 200) / 200;
    const sig = JSON.stringify(vitals);
    if (!events.length && sig === this.lastVitals) return;
    this.lastVitals = sig; this.events = [];
    void this.net.invokeMethodAsync('OnFrame', JSON.stringify({ events, vitals } satisfies FrameBatch));
  }

  private count(now: number): void {
    this.frames++;
    if (now - this.fpsAt < 1000) return;
    this.fps = Math.round((this.frames * 1000) / (now - this.fpsAt)); this.frames = 0; this.fpsAt = now;
    if (this.settings.showFps && this.sim) void this.net.invokeMethodAsync('OnFps', this.fps, this.governor.scale);
  }

  pause(on: boolean): void { if (this.link && on) return; this.paused = on; this.audio.pause(on); this.host.style.cursor = on || !this.sim ? '' : 'none'; if (!on) this.last = performance.now(); }
  revive(): void { this.sim?.revive(); this.link?.revive(); }
  action(name: string, down: boolean): void { this.input?.action(name, down); }
  setDifficulty(json: string): void { if (this.sim) { const d = JSON.parse(json) as DifficultySettings; this.sim.difficulty = d; this.sim.maxAttackers = d.attackers; } }
  applySettings(json: string): void {
    const next = { ...DEFAULTS, ...(JSON.parse(json) as Partial<RendererSettings>) };
    if (next.quality !== this.settings.quality) this.governor = new ResolutionGovernor();
    Object.assign(this.settings, next);
    this.audio.apply(this.settings); this.overlay?.setShape(this.settings.crosshair); this.fit();
  }
  sound(name: string): void { this.audio.ui(name); }
  /** Dialogue is chosen by the campaign layer, which also knows who is speaking. */
  voice(key: string, speaker: string, letters: number): void { this.audio.voice(key, speaker, letters); }
  menuMusic(theme: string | null): Promise<void> { return theme ? this.audio.start(theme) : Promise.resolve(this.audio.stop()); }

  // ---------------------------------------------------------------- turntable
  async showPreview(kind: 'weapon' | 'enemy' | 'boss' | 'item', model: string, rig: 'humanoid' | 'quad', height: number, silhouette = false): Promise<void> {
    if (this.sim) return;
    this.preview ??= new PreviewScene(this.renderer, this.assets);
    this.canvas.style.visibility = 'visible';
    this.fit();
    await this.preview.show(kind, model, rig, height, silhouette);
    this.loop();
  }
  hidePreview(): void { if (!this.preview) return; this.preview.dispose(); this.preview = null; cancelAnimationFrame(this.raf); this.canvas.style.visibility = 'hidden'; }

  stats(): Record<string, unknown> {
    const i = this.renderer.info.render as { drawCalls: number; triangles: number };
    return { fps: this.fps, backend: this.backend, scale: this.governor.scale, drawCalls: i.drawCalls, triangles: i.triangles, width: this.canvas.width, height: this.canvas.height, state: this.sim?.state ?? 'none', time: this.sim?.clock ?? 0 };
  }
  /** Lets the bot play the running mission; end-to-end tests use it to reach the results screen. */
  autopilot(skill = 0.85): void { if (this.sim) this.pilot = new Autopilot(this.sim, skill); }
  /** Direct access for tests and the harness. */
  get simulation(): GameSim | null { return this.sim; }

  stop(): void {
    cancelAnimationFrame(this.raf);
    this.hidePreview();
    void this.link?.stop(); this.link = null;
    this.input?.dispose(); this.input = null; this.pilot = null;
    this.view?.dispose(); this.view = null; this.sim = null;
    this.overlay?.dispose(); this.overlay = null;
    this.events = [];
    this.host.style.cursor = '';
    this.audio.stop();
    this.canvas.style.visibility = 'hidden';
  }
  dispose(): void { this.token++; this.stop(); this.resize.disconnect(); this.audio.dispose(); this.renderer.dispose(); this.canvas.remove(); }
}

export { TARGETS, homography } from './input/calibration';
export const create = (host: HTMLElement, net: Host, settings: string, base: string): Promise<Koboi> => Koboi.create(host, net, settings, base);
