import { type Buf, bandpass, chord, decay, drive, lowpass, make, metal, midi, mix, noiseHit, normalise, osc, pluck, random, saw, square, sweep } from './synth';

/** Instruments are rendered once at a reference pitch and transposed with playbackRate. */
export const INSTRUMENTS: Record<string, { base: number; build: () => Buf }> = {
  kick: { base: 60, build: () => normalise(mix([sweep(0.32, 165, 44, 11), 1], [noiseHit(0.02, 160, (x) => x), 0.35])) },
  snare: { base: 60, build: () => normalise(mix([noiseHit(0.22, 19, bandpass(2300, 0.6)), 1], [sweep(0.13, 240, 150, 22), 0.7])) },
  hat: { base: 60, build: () => { const b = bandpass(8800, 1); return normalise(make(0.06, (t) => b(random()) * decay(t, 70))); } },
  shaker: { base: 60, build: () => { const b = bandpass(6200, 1.4); return normalise(make(0.09, (t) => b(random()) * Math.sin((t / 0.09) * Math.PI))); } },
  dung: { base: 60, build: () => { const o = osc((t) => 92 + 52 * Math.exp(-t * 9) + 26 * Math.exp(-((t - 0.13) ** 2) * 260)); return normalise(make(0.5, (t) => o(t) * decay(t, 6.5))); } },
  tak: { base: 60, build: () => normalise(mix([noiseHit(0.05, 70, bandpass(1900, 1.4)), 1], [sweep(0.09, 480, 330, 34), 0.8])) },
  gong: { base: 48, build: () => metal(midi(36), 4.2, 0.8, [[1, 1, 1], [1.006, 0.8, 0.9], [2.02, 0.35, 1.8], [2.74, 0.22, 2.6], [4.1, 0.1, 4]]) },
  saron: { base: 72, build: () => metal(midi(72), 1.5, 3.2, [[1, 1, 1], [2.71, 0.36, 2.4], [5.15, 0.16, 4.5]]) },
  bonang: { base: 72, build: () => metal(midi(72), 0.9, 5.5, [[1, 1, 1], [1.52, 0.45, 1.6], [3.46, 0.22, 3]]) },
  gambang: { base: 72, build: () => metal(midi(72), 0.4, 13, [[1, 1, 1], [3.9, 0.3, 2.6]]) },
  suling: { base: 72, build: () => { const o = osc((t) => midi(72) * (1 + 0.007 * Math.sin(t * 33) * Math.min(1, t * 3))), o2 = osc(() => midi(84)), b = bandpass(midi(72) * 2, 3); return normalise(make(0.75, (t) => (o(t) + o2(t) * 0.16 + b(random()) * 0.35) * Math.min(1, t * 22) * Math.min(1, (0.75 - t) * 7))); } },
  bass: { base: 36, build: () => { const o = osc(() => midi(36), saw), s = osc(() => midi(36)), lp = lowpass((t) => 1500 * Math.exp(-t * 8) + 260); return normalise(make(0.5, (t) => drive(lp(o(t), t) + s(t) * 0.7, 1.5) * decay(t, 3.4) * Math.min(1, t * 400))); } },
  sub: { base: 36, build: () => { const o = osc(() => midi(36)); return normalise(make(2.4, (t) => drive(o(t), 1.4) * Math.min(1, t * 8) * Math.min(1, (2.4 - t) * 2))); } },
  pluck: { base: 60, build: () => normalise(pluck(midi(60), 1.1, 0.5, 0.6)) },
  mandolin: { base: 72, build: () => { const a = pluck(midi(72), 0.5, 0.52, 0.9), b = pluck(midi(72) * 1.004, 0.5, 0.52, 0.9); return normalise(mix([a, 1], [b, 0.8, 0.07], [a, 0.65, 0.14])); } },
  guitar: { base: 48, build: () => { const a = pluck(midi(48), 0.9, 0.5, 0.8), b = pluck(midi(55), 0.9, 0.5, 0.8), lp = lowpass(3300); return normalise(make(0.9, (t, i) => lp(drive((a[i]! + b[i]!) * 1.4, 6), t))); } },
  organ: { base: 60, build: () => { const o = [1, 2, 3, 4].map((k) => osc((t) => midi(60) * k * (1 + 0.003 * Math.sin(t * 40)))); return normalise(make(0.42, (t) => o.reduce((s, x, i) => s + x(t) / (i + 1.4), 0) * Math.min(1, t * 200) * Math.min(1, (0.42 - t) * 20))); } },
  brass: { base: 60, build: () => { const a = osc((t) => midi(60) * (1 - 0.03 * Math.exp(-t * 40)), saw), b = osc(() => midi(60) * 1.005, saw), lp = lowpass((t) => 600 + 3200 * Math.min(1, t * 14) * Math.exp(-t * 2.5)); return normalise(make(0.6, (t) => lp(a(t) + b(t), t) * Math.min(1, t * 60) * Math.min(1, (0.6 - t) * 9))); } },
  strings: { base: 60, build: () => { const o = [0.994, 1, 1.006].map((k) => osc((t) => midi(60) * k * (1 + 0.003 * Math.sin(t * 34)), saw)), lp = lowpass(2100); return normalise(make(1.3, (t) => lp(o.reduce((s, x) => s + x(t), 0), t) * Math.min(1, t * 9) * Math.min(1, (1.3 - t) * 4))); } },
  stab: { base: 60, build: () => chord([midi(60), midi(60) * 1.005, midi(48)], 0.3, 9, saw, 2600) },
  lead: { base: 72, build: () => { const o = osc((t) => midi(72) * (1 + 0.006 * Math.sin(t * 36)), square), lp = lowpass(3600); return normalise(make(0.36, (t) => lp(o(t), t) * Math.min(1, t * 200) * decay(t, 3.4))); } },
  pad: { base: 60, build: () => { const o = [0.5, 0.996, 1.004, 1.5].map((k) => osc(() => midi(60) * k, saw)), lp = lowpass((t) => 420 + 380 * Math.sin((t / 3) * Math.PI)); return normalise(make(3, (t) => lp(o.reduce((s, x) => s + x(t), 0), t) * Math.sin((t / 3) * Math.PI) ** 0.6)); } },
  choir: { base: 60, build: () => { const o = [0.997, 1, 1.004, 2].map((k) => osc((t) => midi(60) * k * (1 + 0.006 * Math.sin(t * 29 + k)), saw)), a = bandpass(620, 3), b = bandpass(1080, 4); return normalise(make(2.2, (t) => { const x = o.reduce((s, f) => s + f(t), 0); return (a(x) + b(x) * 0.6) * Math.min(1, t * 4) * Math.min(1, (2.2 - t) * 2.2); })); } },
  cak: { base: 60, build: () => { const a = bandpass(950, 3), b = bandpass(1900, 4), o = osc(() => 190, saw); return normalise(make(0.1, (t) => { const x = o(t) + random() * 0.7; return (a(x) + b(x) * 0.7) * decay(t, 30); })); } },
  clang: { base: 60, build: () => metal(330, 0.7, 7, [[1, 1, 1], [1.37, 0.8, 1.2], [2.13, 0.7, 1.4], [3.61, 0.4, 2.2]]) },
  drone: { base: 48, build: () => { const o = [1, 1.012, 1.498, 0.5].map((k) => osc((t) => midi(48) * k * (1 + 0.004 * Math.sin(t * 1.7 * k)), saw)), lp = lowpass((t) => 240 + 160 * Math.sin((t / 4) * Math.PI)); return normalise(make(4, (t) => lp(o.reduce((s, x) => s + x(t), 0) + random() * 0.2, t) * Math.sin((t / 4) * Math.PI) ** 0.5)); } },
};

const PELOG = [0, 1.2, 2.7, 5.4, 6.8, 7.9, 9.5], SLENDRO = [0, 2.4, 4.8, 7.2, 9.6], MINOR = [0, 2, 3, 5, 7, 8, 10], PENTA = [0, 3, 5, 7, 10], HARMONIC = [0, 2, 3, 5, 7, 8, 11], DORIAN = [0, 2, 3, 5, 7, 9, 10];

/**
 * One bar is 16 steps. Digits and a-f are scale degrees, `x` a plain hit, `X` an accent, `o` a ghost note, `.` silence.
 * Several patterns alternate bar by bar. `min` is the intensity (0 explore, 1 alert, 2 combat, 3 boss) that brings a layer in.
 */
export interface Layer { inst: string; oct?: number; gain: number; min: number; max?: number; bars: string[]; follow?: boolean; pan?: number; wet?: number; }
export interface Theme { bpm: number; root: number; scale: number[]; roots: number[]; swing?: number; layers: Layer[]; }

const koplo: Layer[] = [
  { inst: 'dung', gain: 0.9, min: 0, bars: ['x...x..x..x.x...', 'x...x..x..x.x.xx'] }, { inst: 'tak', gain: 0.5, min: 0, bars: ['..x..xx...x..x.x', '..x..xx..xx..xXX'], pan: 0.2 },
  { inst: 'kick', gain: 0.85, min: 1, bars: ['x...x...x...x...'] }, { inst: 'hat', gain: 0.24, min: 1, bars: ['..x...x...x...x.', '..x...x...x..xx.'], pan: -0.25 }, { inst: 'snare', gain: 0.5, min: 2, bars: ['....X.......X...', '....X.......X.xx'] },
];
export const THEMES: Record<string, Theme> = {
  menu: { bpm: 102, root: 45, scale: MINOR, roots: [0, 0, 5, 4], swing: 0.08, layers: [
    { inst: 'dung', gain: 0.8, min: 0, bars: ['x..x..x...x.x...', 'x..x..x...x.x.x.'] }, { inst: 'tak', gain: 0.35, min: 0, bars: ['..x..x..x..x..x.', '..x..x..x..xx.xx'], pan: 0.3 }, { inst: 'shaker', gain: 0.18, min: 0, bars: ['x.x.x.x.x.x.x.x.'], pan: -0.3 },
    { inst: 'bass', gain: 0.7, min: 0, bars: ['0..0..4.0...7.4.', '0..0..4.0.2.4.2.'], follow: true }, { inst: 'suling', gain: 0.42, min: 0, wet: 0.5, bars: ['................', '7...9.7.6...4...', '................', '4..6.7..9...b...'] }, { inst: 'mandolin', gain: 0.3, min: 0, pan: -0.35, bars: ['..4...2.....4...', '..6...4...2.....'], follow: true }, { inst: 'saron', gain: 0.22, min: 0, wet: 0.6, pan: 0.4, bars: ['7.......9.......', '................'] }] },
  jakarta: { bpm: 118, root: 40, scale: DORIAN, roots: [0, 0, 3, 4], layers: [
    { inst: 'kick', gain: 0.95, min: 0, bars: ['x.....x...x.....', 'x.....x...x..x..'] }, { inst: 'hat', gain: 0.25, min: 0, bars: ['x.x.x.x.x.x.x.x.', 'x.x.x.xxx.x.x.xx'], pan: 0.2 }, { inst: 'bass', gain: 0.8, min: 0, bars: ['0..0.0..7.0..46.', '0..0.0..4.2..0..'], follow: true },
    { inst: 'snare', gain: 0.65, min: 1, bars: ['....X.......X...', '....X..o....X..o'] }, { inst: 'dung', gain: 0.5, min: 1, bars: ['..x..x....x..x..'], pan: -0.3 }, { inst: 'guitar', gain: 0.5, min: 2, bars: ['0..00..0..0.0...', '0..00..0..3.4...'], follow: true, pan: -0.25 }, { inst: 'brass', gain: 0.42, min: 2, bars: ['................', '7.7..6..4.......', '................', '4..6..7...9.....'], wet: 0.3 },
    { inst: 'lead', gain: 0.32, min: 3, bars: ['7.9.b.9.7.6.4...', '7.9.b.d.b.9.7...'], pan: 0.3, wet: 0.35 }, { inst: 'kick', gain: 0.6, min: 3, bars: ['..x...x...x...x.'] }] },
  dangdut: { bpm: 134, root: 43, scale: HARMONIC, roots: [0, 3, 4, 0], layers: [...koplo, { inst: 'bass', gain: 0.8, min: 0, bars: ['0...4.0...4.0.2.', '0...4.0...2.4.6.'], follow: true }, { inst: 'suling', gain: 0.5, min: 0, wet: 0.45, bars: ['7.8.9...8.7.6...', '................', '9.b.9.8.7...4...', '................'] }, { inst: 'organ', gain: 0.32, min: 1, bars: ['..4...4...4...4.', '..4...4..44...4.'], follow: true, pan: 0.3 }, { inst: 'mandolin', gain: 0.4, min: 2, pan: -0.3, bars: ['7.7.8.7.6.4.6...', '4.4.6.7.8.7.6.4.'] }, { inst: 'guitar', gain: 0.5, min: 3, bars: ['0.0.0.0.0.0.0.0.'], follow: true }] },
  gamelan: { bpm: 92, root: 50, scale: PELOG, roots: [0, 0, 3, 4], layers: [
    { inst: 'gong', gain: 0.75, min: 0, oct: 0, wet: 0.5, bars: ['0...............', '................', '................', '................'] }, { inst: 'saron', gain: 0.42, min: 0, wet: 0.4, pan: -0.2, bars: ['0...3...4...3...', '4...5...4...3...', '0...1...3...1...', '4...3...1...0...'] }, { inst: 'bonang', gain: 0.3, min: 0, wet: 0.4, pan: 0.3, bars: ['..0...3...4...3.', '..4...5...4...3.'] },
    { inst: 'dung', gain: 0.7, min: 1, bars: ['x.....x...x.....', 'x..x..x...x.x...'] }, { inst: 'tak', gain: 0.4, min: 1, bars: ['...x....x....xx.'] }, { inst: 'gambang', gain: 0.35, min: 2, pan: 0.4, bars: ['0134310143453143', '4543134310134310'], oct: 1 }, { inst: 'kick', gain: 0.9, min: 2, bars: ['x...x...x...x...'] }, { inst: 'strings', gain: 0.35, min: 2, wet: 0.5, bars: ['0.......3.......', '4.......3.......'] }, { inst: 'choir', gain: 0.42, min: 3, wet: 0.6, bars: ['0...............', '4...............'] }, { inst: 'guitar', gain: 0.4, min: 3, oct: -1, bars: ['0..0..0.0..0..0.'], follow: true }] },
  betawi: { bpm: 122, root: 48, scale: SLENDRO, roots: [0, 2, 3, 0], layers: [
    { inst: 'dung', gain: 0.8, min: 0, bars: ['x...x.x.x...x.x.', 'x...x.x.x.xxx.xx'] }, { inst: 'tak', gain: 0.45, min: 0, bars: ['..x...x...x...x.', '..x.x.x...x.x.xx'], pan: 0.25 }, { inst: 'gambang', gain: 0.45, min: 0, pan: -0.3, bars: ['5.6.7.6.5.3.2.3.', '5.7.8.7.6.5.3.2.'] }, { inst: 'bass', gain: 0.6, min: 0, bars: ['0...3...0...2...'], follow: true },
    { inst: 'brass', gain: 0.45, min: 1, bars: ['5...5.6.7...6...', '8...7.6.5.......'], wet: 0.25 }, { inst: 'snare', gain: 0.45, min: 2, bars: ['..x...x...x...x.', '..x...x...x.xxxx'] }, { inst: 'mandolin', gain: 0.38, min: 2, pan: 0.35, bars: ['a.9.8.7.8.7.6.5.', '7.8.9.8.a.9.8.7.'] }, { inst: 'kick', gain: 0.8, min: 2, bars: ['x...x...x...x...'] }, { inst: 'guitar', gain: 0.42, min: 3, bars: ['0.0.0..00.0.0..0'], follow: true }] },
  horror: { bpm: 72, root: 41, scale: PELOG, roots: [0, 1, 0, 4], layers: [
    { inst: 'drone', gain: 0.6, min: 0, wet: 0.6, bars: ['0...............', '................'] }, { inst: 'saron', gain: 0.2, min: 0, wet: 0.8, pan: 0.5, bars: ['................', '......b.........', '................', '..8.......7.....'] }, { inst: 'gong', gain: 0.5, min: 0, wet: 0.7, bars: ['0...............', '................', '................', '................'] },
    { inst: 'dung', gain: 0.7, min: 1, bars: ['x.......x.x.....', 'x.......x...x...'] }, { inst: 'strings', gain: 0.32, min: 1, wet: 0.6, bars: ['1.......0.......', '1.......2.......'], oct: 1 }, { inst: 'tak', gain: 0.4, min: 2, bars: ['x..x..x.x..x..x.'], pan: -0.3 }, { inst: 'kick', gain: 0.9, min: 2, bars: ['x..x....x..x....'] }, { inst: 'bass', gain: 0.6, min: 2, bars: ['0..0..1.0..0..4.'], follow: true }, { inst: 'choir', gain: 0.45, min: 3, wet: 0.7, bars: ['0.......1.......', '4.......1.......'] }, { inst: 'clang', gain: 0.4, min: 3, wet: 0.4, bars: ['x...............', '........x.......'] }] },
  jungle: { bpm: 104, root: 45, scale: PENTA, roots: [0, 0, 3, 2], layers: [
    { inst: 'dung', gain: 0.85, min: 0, bars: ['x..x..x.x..x.x..', 'x..x..x.x.xx.xx.'] }, { inst: 'shaker', gain: 0.25, min: 0, bars: ['x.xxx.xxx.xxx.xx'], pan: 0.35 }, { inst: 'suling', gain: 0.45, min: 0, wet: 0.7, bars: ['5.......7...6...', '................', '8...7...5.......', '................'] }, { inst: 'pad', gain: 0.32, min: 0, wet: 0.5, bars: ['0...............', '................'] },
    { inst: 'tak', gain: 0.45, min: 1, bars: ['..x.x..x..x.x.xx'], pan: -0.3 }, { inst: 'bass', gain: 0.7, min: 1, bars: ['0..0..2.0...3...'], follow: true }, { inst: 'kick', gain: 0.85, min: 2, bars: ['x...x...x...x...'] }, { inst: 'gambang', gain: 0.4, min: 2, bars: ['5.7.8.7.a.8.7.5.', '5.5.7.8.7.5.4.3.'], pan: 0.3 }, { inst: 'choir', gain: 0.38, min: 3, wet: 0.5, bars: ['0.......3.......'] }, { inst: 'snare', gain: 0.45, min: 3, bars: ['....X.......X.x.'] }] },
  bali: { bpm: 144, root: 48, scale: PELOG, roots: [0, 0, 4, 3], layers: [
    { inst: 'gong', gain: 0.7, min: 0, wet: 0.5, bars: ['0...............', '................'] }, { inst: 'bonang', gain: 0.4, min: 0, pan: -0.35, bars: ['0.1.3.1.0.1.3.4.', '4.3.1.3.4.5.4.3.'], oct: 1 }, { inst: 'saron', gain: 0.34, min: 0, pan: 0.35, wet: 0.35, bars: ['.1.3.1.0.1.3.4.3', '.3.1.3.4.5.4.3.1'], oct: 1 },
    { inst: 'cak', gain: 0.55, min: 1, pan: -0.2, bars: ['x.xx.xx.x.xx.xx.'] }, { inst: 'cak', gain: 0.4, min: 2, pan: 0.3, bars: ['.x.x.x.x.x.x.x.x'] }, { inst: 'dung', gain: 0.8, min: 1, bars: ['x...x..xx...x.x.'] }, { inst: 'kick', gain: 0.85, min: 2, bars: ['x...x...x...x...'] }, { inst: 'strings', gain: 0.32, min: 3, wet: 0.4, bars: ['0.......4.......', '3.......1.......'] }, { inst: 'guitar', gain: 0.42, min: 3, bars: ['0.00.0.00.0.0.00'], follow: true }] },
  sea: { bpm: 110, root: 43, scale: MINOR, roots: [0, 5, 3, 4], layers: [
    { inst: 'pluck', gain: 0.55, min: 0, bars: ['0.4.7.4.0.4.7.9.', '0.4.7.4.2.4.7.4.'], follow: true, pan: -0.25 }, { inst: 'pad', gain: 0.35, min: 0, wet: 0.5, bars: ['0...............'], follow: true }, { inst: 'dung', gain: 0.7, min: 0, bars: ['x.....x.x.......'] }, { inst: 'suling', gain: 0.4, min: 0, wet: 0.6, bars: ['7...9...b...9...', '7...6...4.......', '................', '................'] },
    { inst: 'snare', gain: 0.5, min: 1, bars: ['....x..x....x.xx'] }, { inst: 'bass', gain: 0.7, min: 1, bars: ['0...0.4.0...0...'], follow: true }, { inst: 'brass', gain: 0.45, min: 2, bars: ['7...7.9.b...9.7.', '6...6.7.9...7...'], wet: 0.35 }, { inst: 'kick', gain: 0.9, min: 2, bars: ['x...x...x...x...'] }, { inst: 'strings', gain: 0.4, min: 3, bars: ['0.0.0.0.0.0.0.0.'], follow: true }, { inst: 'choir', gain: 0.4, min: 3, wet: 0.5, bars: ['0.......4.......'], follow: true }] },
  industrial: { bpm: 126, root: 38, scale: PENTA, roots: [0, 0, 1, 0], layers: [
    { inst: 'kick', gain: 1, min: 0, bars: ['x...x...x...x...'] }, { inst: 'clang', gain: 0.35, min: 0, bars: ['....x.......x...', '....x.....x.x...'], pan: 0.3, wet: 0.3 }, { inst: 'bass', gain: 0.8, min: 0, bars: ['0.00.0.00.0.0.00'], follow: true }, { inst: 'hat', gain: 0.25, min: 1, bars: ['..x...x...x...x.'] }, { inst: 'snare', gain: 0.6, min: 1, bars: ['....X.......X...'] },
    { inst: 'guitar', gain: 0.6, min: 2, bars: ['0.0..0.0..0.3.2.', '0.0..0.0..3.2.0.'], follow: true }, { inst: 'dung', gain: 0.5, min: 2, bars: ['..x..x..x..x..x.'], pan: -0.3 }, { inst: 'lead', gain: 0.3, min: 3, bars: ['a.a.8.a.7.5.7...', 'a.a.8.a.c.a.8...'], wet: 0.3 }, { inst: 'choir', gain: 0.4, min: 3, wet: 0.4, bars: ['0.......1.......'] }] },
  orchestra: { bpm: 88, root: 43, scale: MINOR, roots: [0, 5, 2, 6], layers: [
    { inst: 'strings', gain: 0.45, min: 0, wet: 0.5, bars: ['0.......2.......', '4.......2.......'], follow: true }, { inst: 'pad', gain: 0.35, min: 0, wet: 0.5, bars: ['0...............'], follow: true }, { inst: 'saron', gain: 0.25, min: 0, wet: 0.7, pan: 0.4, bars: ['b...9...7.......', '................'] }, { inst: 'kick', gain: 0.8, min: 1, bars: ['x.....x.x.......'] },
    { inst: 'dung', gain: 0.8, min: 1, bars: ['x..x..x.x..x..xx'] }, { inst: 'strings', gain: 0.45, min: 2, bars: ['0.0.0.0.0.0.0.0.'], follow: true, oct: 1 }, { inst: 'brass', gain: 0.55, min: 2, wet: 0.4, bars: ['0.......4...7...', '9.......7.......'] }, { inst: 'snare', gain: 0.45, min: 2, bars: ['x.xxx.xxx.xxxxxx'] }, { inst: 'choir', gain: 0.5, min: 3, wet: 0.5, bars: ['7.......9.......', 'b.......9.......'] }, { inst: 'gong', gain: 0.6, min: 3, wet: 0.4, bars: ['0...............', '................'] }] },
  final: { bpm: 150, root: 40, scale: HARMONIC, roots: [0, 5, 3, 4], layers: [
    { inst: 'kick', gain: 0.95, min: 0, bars: ['x...x...x...x...'] }, { inst: 'bass', gain: 0.75, min: 0, bars: ['0.0.0.0.0.0.0.2.'], follow: true }, { inst: 'saron', gain: 0.34, min: 0, wet: 0.4, bars: ['7.8.9.8.7.4.7...', '9.8.7.6.7.......'] }, { inst: 'dung', gain: 0.6, min: 1, bars: ['..x..x.x..x..x.x'], pan: 0.2 }, { inst: 'snare', gain: 0.6, min: 1, bars: ['....X.......X...', '....X.......X.xx'] }, { inst: 'hat', gain: 0.24, min: 1, bars: ['x.x.x.x.x.x.x.x.'] },
    { inst: 'guitar', gain: 0.55, min: 2, bars: ['0.00.0.00.0.0.00'], follow: true, pan: -0.25 }, { inst: 'brass', gain: 0.45, min: 2, wet: 0.35, bars: ['7...9...b...a...', '9...7...6.......'] }, { inst: 'choir', gain: 0.5, min: 3, wet: 0.5, bars: ['0.......4.......'], follow: true }, { inst: 'lead', gain: 0.3, min: 3, pan: 0.3, bars: ['e.b.9.b.e.b.9.b.', 'd.b.9.b.d.b.a.b.'] }, { inst: 'cak', gain: 0.4, min: 3, bars: ['x.xx.xx.x.xx.xx.'] }] },
};

/** Semitones above the theme root for a scale degree, wrapping into higher octaves. */
export const degree = (scale: readonly number[], d: number): number => scale[((d % scale.length) + scale.length) % scale.length]! + 12 * Math.floor(d / scale.length);
export interface NoteOn { inst: string; note: number; velocity: number; layer: Layer; }
const STEP = /[0-9a-f]/;

/** Notes a theme plays on one 16th step. Pure, so tests can check every theme without an AudioContext. */
export function notesAt(theme: Theme, bar: number, step: number, intensity: number): NoteOn[] {
  const out: NoteOn[] = [];
  for (const l of theme.layers) {
    if (intensity < l.min || (l.max !== undefined && intensity > l.max)) continue;
    const c = l.bars[bar % l.bars.length]![step]!;
    if (c === '.') continue;
    const drum = c === 'x' || c === 'X' || c === 'o';
    const root = l.follow ? theme.roots[bar % theme.roots.length]! : 0;
    const note = drum ? INSTRUMENTS[l.inst]!.base : theme.root + degree(theme.scale, (STEP.test(c) ? parseInt(c, 16) : 0) + root) + 12 * (l.oct ?? 0);
    out.push({ inst: l.inst, note, velocity: c === 'X' ? 1.25 : c === 'o' ? 0.45 : 1, layer: l });
  }
  return out;
}
