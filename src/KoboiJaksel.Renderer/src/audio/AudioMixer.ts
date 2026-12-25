import { Vector3, type PerspectiveCamera } from 'three';
import type { RendererSettings } from '../contracts';
import { clamp, clamp01 } from '../engine/math';
import type { AudioEngine, Mood } from './AudioEngine';
import { INSTRUMENTS, THEMES, notesAt, type Theme } from './music';
import { SFX } from './sfx';
import { type Buf, RATE, babble, decay, random } from './synth';

const LEVEL: Record<Mood, number> = { explore: 0, alert: 1, combat: 2, boss: 3, victory: 0, defeat: -1 };
const LOOKAHEAD = 0.18, TICK = 45, VOICES = 30;
const WEAPON_GAIN: Record<string, number> = { smg: 0.4, flamethrower: 0.45, cryo: 0.42, pistol: 0.55, rifle: 0.6, special: 0.6, shotgun: 0.8, revolver: 0.75, launcher: 0.8, cannon: 0.95, ultimate: 1 };

/** Web Audio graph: synthesised effects, adaptive music in four intensities, positional panning and ducking. */
export class AudioMixer implements AudioEngine {
  private ctx: AudioContext | null = null;
  private master!: GainNode; private sfx!: GainNode; private music!: GainNode; private voiceBus!: GainNode; private filter!: BiquadFilterNode; private wet!: GainNode; private duck!: GainNode;
  private readonly buffers = new Map<string, AudioBuffer>();
  private theme: Theme | null = null;
  private timer = 0; private nextAt = 0; private step = 0; private bar = 0;
  private intensity = 0; private wanted = 0;
  private live = 0;
  private readonly recent = new Map<string, number>();
  private readonly pos = new Vector3(); private readonly right = new Vector3();
  private heart = 0; private lastHeart = 0;
  private voices: Set<string> | null = null; private speaking: AudioBufferSourceNode | null = null;

  constructor(private settings: RendererSettings, private readonly voiceBase: string) {
    // Browsers only allow sound after a gesture; the first one unlocks everything.
    const unlock = () => { this.ensure(); void this.ctx?.resume(); };
    for (const k of ['pointerdown', 'keydown', 'gamepadconnected']) window.addEventListener(k, unlock, { passive: true });
    this.unlock = () => { for (const k of ['pointerdown', 'keydown', 'gamepadconnected']) window.removeEventListener(k, unlock); };
  }
  private readonly unlock: () => void;

  private ensure(): AudioContext | null {
    if (this.ctx) return this.ctx;
    if (typeof AudioContext === 'undefined') return null;
    const c = (this.ctx = new AudioContext({ latencyHint: 'interactive' })), g = () => c.createGain();
    const comp = c.createDynamicsCompressor();
    comp.threshold.value = -14; comp.ratio.value = 5; comp.attack.value = 0.004; comp.release.value = 0.16;
    this.master = g(); this.sfx = g(); this.music = g(); this.voiceBus = g(); this.wet = g(); this.duck = g();
    this.filter = c.createBiquadFilter(); this.filter.type = 'lowpass'; this.filter.frequency.value = 18000;
    const hall = c.createConvolver();
    hall.buffer = this.impulse(1.7, 3.4);
    this.music.connect(this.filter).connect(this.duck).connect(this.master);
    this.sfx.connect(this.master); this.voiceBus.connect(this.master);
    this.wet.gain.value = 0.32; this.wet.connect(hall).connect(this.master);
    this.master.connect(comp).connect(c.destination);
    this.levels();
    return c;
  }
  /** Stereo decaying noise. Convolver buffers must use the context's own sample rate. */
  private impulse(seconds: number, k: number): AudioBuffer {
    const c = this.ctx!, a = c.createBuffer(2, Math.ceil(seconds * c.sampleRate), c.sampleRate);
    for (let ch = 0; ch < 2; ch++) { const d = a.getChannelData(ch); for (let i = 0; i < d.length; i++) d[i] = random() * decay(i / c.sampleRate, k) * 0.5; }
    return a;
  }
  private levels(): void {
    if (!this.ctx) return;
    const s = this.settings, t = this.ctx.currentTime;
    this.master.gain.setTargetAtTime(s.master, t, 0.03); this.sfx.gain.setTargetAtTime(s.sfx, t, 0.03); this.music.gain.setTargetAtTime(s.music * 0.5, t, 0.03); this.voiceBus.gain.setTargetAtTime(s.voice * 1.4, t, 0.03);
  }
  apply(s: RendererSettings): void { this.settings = s; this.levels(); }

  private toBuffer(b: Buf): AudioBuffer { const a = this.ctx!.createBuffer(1, b.length, RATE); a.copyToChannel(b, 0); return a; }
  private get(name: string): AudioBuffer | null {
    if (!this.ctx) return null;
    let b = this.buffers.get(name);
    if (!b) { const f = SFX[name] ?? INSTRUMENTS[name]?.build; if (!f) return null; this.buffers.set(name, (b = this.toBuffer(f()))); }
    return b;
  }

  private shoot(name: string, gain: number, pan = 0, rate = 1, wet = 0.12): void {
    const c = this.ctx;
    if (!c || c.state !== 'running' || this.live >= VOICES || gain < 0.01) return;
    const now = c.currentTime;
    if (now - (this.recent.get(name) ?? -1) < 0.028) return;
    this.recent.set(name, now);
    const b = this.get(name);
    if (!b) return;
    const s = c.createBufferSource(), g = c.createGain(), p = c.createStereoPanner();
    s.buffer = b; s.playbackRate.value = rate; g.gain.value = gain; p.pan.value = clamp(pan, -1, 1);
    s.connect(g).connect(p).connect(this.sfx);
    if (wet > 0) { const w = c.createGain(); w.gain.value = wet; p.connect(w).connect(this.wet); }
    this.live++;
    s.onended = () => { this.live--; p.disconnect(); };
    s.start();
  }
  weapon(sound: string, player: number): void { this.shoot(sound, WEAPON_GAIN[sound] ?? 0.6, player ? 0.25 : 0.05, 0.95 + Math.random() * 0.1, 0.2); }
  ui(name: string, gain = 0.7): void {
    this.ensure();
    this.shoot(name, gain, 0, 1, name.startsWith('event_') || name.includes('boss') ? 0.4 : 0.1);
    if (name === 'crash' || name === 'boss_roar' || name === 'thunder') this.dip(0.45, 0.8);
  }
  at(name: string, p: Vector3, gain = 1): void {
    const d = this.pos.distanceTo(p), dx = (p.x - this.pos.x) * this.right.x + (p.z - this.pos.z) * this.right.z;
    this.shoot(name, gain * Math.min(1, 7 / (4 + d)), (dx / (d + 1)) * 0.9, 0.93 + Math.random() * 0.14, clamp01(d / 30) * 0.5);
    if (name === 'explosion') this.dip(0.6, 0.4);
  }
  private dip(to: number, seconds: number): void { const g = this.duck?.gain, t = this.ctx?.currentTime ?? 0; if (!g) return; g.cancelScheduledValues(t); g.setTargetAtTime(to, t, 0.02); g.setTargetAtTime(1, t + seconds * 0.4, seconds * 0.4); }

  listen(cam: PerspectiveCamera, fear: number, timeScale: number): void {
    this.pos.copy(cam.position); this.right.set(1, 0, 0).applyQuaternion(cam.quaternion);
    const c = this.ctx;
    if (!c) return;
    this.filter.frequency.setTargetAtTime(timeScale < 0.7 ? 620 : 18000 - 13000 * clamp01(fear), c.currentTime, 0.08);
    this.heart = fear;
    if (fear > 0.35 && c.currentTime - this.lastHeart > 1.15 - fear * 0.6) { this.lastHeart = c.currentTime; this.shoot('heartbeat', this.heart * 0.8, 0, 1, 0); }
  }

  // ---------------------------------------------------------------- music
  async start(theme: string): Promise<void> {
    if (!this.ensure()) return;
    const next = THEMES[theme] ?? THEMES['jakarta']!;
    if (this.theme === next && this.timer) return;
    this.stopMusic();
    this.theme = next;
    this.intensity = this.wanted = 0;
    // Render instruments a few at a time so the loading screen keeps animating.
    for (const id of new Set(next.layers.map((l) => l.inst))) { this.get(id); await new Promise((r) => setTimeout(r)); }
    if (this.theme !== next) return;
    this.step = 0; this.bar = 0; this.nextAt = this.ctx!.currentTime + 0.1;
    this.timer = window.setInterval(() => this.schedule(), TICK);
  }
  /** Prepare common effects ahead of the first fight. */
  async preload(names: readonly string[]): Promise<void> { for (const n of names) { this.get(n); await new Promise((r) => setTimeout(r)); } }

  private schedule(): void {
    const c = this.ctx!, th = this.theme;
    if (!th || c.state !== 'running') { this.nextAt = Math.max(this.nextAt, c.currentTime + 0.05); return; }
    const len = 60 / th.bpm / 4;
    if (this.nextAt < c.currentTime - 0.3) this.nextAt = c.currentTime + 0.05;
    while (this.nextAt < c.currentTime + LOOKAHEAD) {
      // Intensity only moves on a beat, which keeps transitions musical.
      if (this.step % 4 === 0) this.intensity = this.wanted;
      const at = this.nextAt + (this.step % 2 ? len * (th.swing ?? 0) : 0);
      if (this.intensity >= 0) for (const n of notesAt(th, this.bar, this.step, this.intensity)) this.note(n.inst, n.note, n.layer.gain * n.velocity, n.layer.pan ?? 0, n.layer.wet ?? 0, at);
      this.nextAt += len;
      if (++this.step === 16) { this.step = 0; this.bar++; }
    }
  }
  private note(inst: string, note: number, gain: number, pan: number, wet: number, at: number): void {
    const c = this.ctx!, b = this.get(inst);
    if (!b) return;
    const s = c.createBufferSource(), g = c.createGain();
    s.buffer = b; s.playbackRate.value = 2 ** ((note - INSTRUMENTS[inst]!.base) / 12); g.gain.value = gain * 0.55;
    let out: AudioNode = s.connect(g);
    if (pan) { const p = c.createStereoPanner(); p.pan.value = pan; out = g.connect(p); }
    out.connect(this.music);
    if (wet) { const w = c.createGain(); w.gain.value = wet * this.settings.music * 0.5; out.connect(w).connect(this.wet); }
    s.onended = () => out.disconnect();
    s.start(at);
  }
  mood(m: Mood): void {
    this.wanted = LEVEL[m];
    if (m === 'victory') this.shoot('perfect', 0.7, 0, 1, 0.4);
    if (m === 'defeat') this.shoot('power_down', 0.6, 0, 1, 0.4);
  }

  // ---------------------------------------------------------------- voice
  /** Plays `<key>.mp3` when a recording is listed in voice/index.json, otherwise short synthetic gibberish. */
  voice(key: string, speaker = '', letters = 24): void {
    const c = this.ctx;
    if (!c || c.state !== 'running' || this.settings.voice <= 0) return;
    void (async () => {
      this.voices ??= new Set(await fetch(`${this.voiceBase}/index.json`).then((r) => (r.ok ? (r.json() as Promise<string[]>) : []), () => []));
      const id = `voice:${key}`;
      let b = this.buffers.get(id);
      if (!b) {
        if (this.voices.has(key)) b = await c.decodeAudioData(await (await fetch(`${this.voiceBase}/${key}.mp3`)).arrayBuffer());
        else {
          let h = 7; for (const ch of speaker) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
          b = this.toBuffer(babble(speaker === 'citra' || speaker === 'rara' ? 215 + (h % 40) : 105 + (h % 60), Math.min(13, Math.max(3, Math.round(letters / 4))), () => (random() + 1) / 2));
        }
        this.buffers.set(id, b);
      }
      this.speaking?.stop();
      const s = c.createBufferSource();
      s.buffer = b; s.connect(this.voiceBus); s.onended = () => { if (this.speaking === s) this.speaking = null; };
      this.speaking = s; this.dip(0.4, b.duration); s.start();
    })().catch((e: unknown) => console.warn(`Voice line "${key}" could not play`, e));
  }

  pause(on: boolean): void { if (on) void this.ctx?.suspend(); else void this.ctx?.resume(); }
  private stopMusic(): void { clearInterval(this.timer); this.timer = 0; this.theme = null; }
  stop(): void { this.stopMusic(); this.speaking?.stop(); if (this.ctx?.state === 'suspended') void this.ctx.resume(); }
  dispose(): void { this.unlock(); this.stopMusic(); void this.ctx?.close(); this.ctx = null; }
}
