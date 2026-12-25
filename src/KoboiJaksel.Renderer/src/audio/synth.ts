/** Offline synthesis. Every sound in the game is computed here once, so there are no audio files to ship or license. */
export const RATE = 32000;
const TAU = Math.PI * 2;
export type Buf = Float32Array<ArrayBuffer>;

let seed = 1234567;
const rnd = () => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 2147483648 - 1; };
export const buf = (seconds: number): Buf => new Float32Array(Math.ceil(seconds * RATE));
export const decay = (t: number, k: number) => Math.exp(-t * k);
const attack = (t: number, a: number) => (t < a ? t / a : 1);

export function make(seconds: number, f: (t: number, i: number) => number): Buf {
  const b = buf(seconds), n = b.length, fade = Math.min(n, 200);
  for (let i = 0; i < n; i++) b[i] = f(i / RATE, i);
  for (let i = 0; i < fade; i++) b[n - 1 - i]! *= i / fade;
  return b;
}
/** Oscillator with a time-varying frequency; keeps phase continuous. */
export function osc(freq: (t: number) => number, shape: (p: number) => number = Math.sin): (t: number) => number {
  let p = 0;
  return (t) => { p += (TAU * freq(t)) / RATE; return shape(p); };
}
const wrap = (p: number) => { const x = p / TAU; return x - Math.floor(x); };
export const saw = (p: number) => wrap(p) * 2 - 1;
export const square = (p: number) => (wrap(p) < 0.5 ? 0.8 : -0.8);
export const tri = (p: number) => Math.abs(wrap(p) * 4 - 2) - 1;

export function lowpass(cut: number | ((t: number) => number)): (x: number, t: number) => number {
  let y = 0, z = 0;
  return (x, t) => { const k = 1 - Math.exp((-TAU * (typeof cut === 'number' ? cut : cut(t))) / RATE); y += (x - y) * k; z += (y - z) * k; return z; };
}
export function bandpass(f: number, q: number): (x: number) => number {
  const w = (TAU * f) / RATE, a = Math.sin(w) / (2 * q), b0 = a / (1 + a), a1 = (-2 * Math.cos(w)) / (1 + a), a2 = (1 - a) / (1 + a);
  let x1 = 0, x2 = 0, y1 = 0, y2 = 0;
  return (x) => { const y = b0 * (x - x2) - a1 * y1 - a2 * y2; x2 = x1; x1 = x; y2 = y1; y1 = y; return y; };
}
export const drive = (x: number, k: number) => Math.tanh(x * k) / Math.tanh(k);
export function normalise(b: Buf, peak = 0.9): Buf { let m = 0; for (const v of b) m = Math.max(m, Math.abs(v)); if (m > 0) for (let i = 0; i < b.length; i++) b[i]! *= peak / m; return b; }
export function mix(...parts: [Buf, number, number?][]): Buf {
  const out = buf(Math.max(...parts.map(([b, , at]) => b.length / RATE + (at ?? 0))));
  for (const [b, g, at] of parts) { const o = Math.floor((at ?? 0) * RATE); for (let i = 0; i < b.length; i++) out[o + i]! += b[i]! * g; }
  return out;
}
/** Karplus-Strong string. */
export function pluck(freq: number, seconds: number, damp = 0.5, bright = 0.6): Buf {
  const n = Math.round(RATE / freq), line = Float32Array.from({ length: n }, () => rnd()), f = lowpass(bright * 9000 + 600);
  for (let i = 0; i < n; i++) line[i] = f(line[i]!, 0);
  let p = 0;
  return make(seconds, () => { const a = line[p]!, b = line[(p + 1) % n]!; line[p] = (a * damp + b * (1 - damp)) * 0.996; p = (p + 1) % n; return a; });
}
/** Struck bronze: inharmonic partials with a slow beating pair, the heart of a gamelan. */
export function metal(freq: number, seconds: number, ring: number, partials: readonly [number, number, number][]): Buf {
  const o = partials.map(([r, g, d]) => ({ a: osc(() => freq * r), b: osc(() => freq * r * 1.0035), g, d }));
  return normalise(make(seconds, (t) => attack(t, 0.002) * o.reduce((s, p) => s + (p.a(t) + p.b(t) * 0.7) * p.g * decay(t, ring * p.d), 0)));
}
export function noiseHit(seconds: number, k: number, filter: (x: number, t: number) => number, a = 0.001): Buf { return make(seconds, (t) => filter(rnd(), t) * attack(t, a) * decay(t, k)); }
export function sweep(seconds: number, from: number, to: number, k: number, shape: (p: number) => number = Math.sin, curve = 6): Buf {
  // Reaches `to` exactly at the end. Positive curves move fast first, negative ones accelerate.
  const o = osc((t) => from + ((to - from) * (1 - Math.exp((-t * curve) / seconds))) / (1 - Math.exp(-curve)), shape);
  return make(seconds, (t) => o(t) * attack(t, 0.002) * decay(t, k));
}
export function chord(freqs: readonly number[], seconds: number, k: number, shape: (p: number) => number, cut: number, a = 0.005): Buf {
  const o = freqs.map((f) => osc(() => f, shape)), lp = lowpass(cut);
  return normalise(make(seconds, (t) => lp(o.reduce((s, x) => s + x(t), 0) / freqs.length, t) * attack(t, a) * decay(t, k)));
}
export const midi = (n: number) => 440 * 2 ** ((n - 69) / 12);
export { rnd as random };

/** Playful gibberish for dialogue without a recording: buzzing vowels, one per syllable, at the speaker's own pitch. */
export function babble(pitch: number, syllables: number, pick: () => number): Buf {
  const VOWELS = [[800, 1250], [330, 2250], [350, 800], [530, 1850], [520, 950]] as const, STEP = 0.092, out = buf(syllables * STEP + 0.08);
  for (let s = 0; s < syllables; s++) {
    const [f1, f2] = VOWELS[Math.floor(pick() * VOWELS.length)]!, a = bandpass(f1, 5), b = bandpass(f2, 8), body = lowpass(260);
    // Pitch drifts down over the sentence, with a small lift inside each syllable.
    const f = pitch * (1.12 - (0.2 * s) / syllables) * (0.94 + pick() * 0.14), voice = osc((t) => f * (1 + 0.06 * Math.sin(t * 34)), saw), at = Math.floor(s * STEP * RATE);
    for (let i = 0, n = Math.floor((STEP - 0.012) * RATE); i < n; i++) {
      const t = i / RATE, x = voice(t), env = Math.sin((Math.PI * i) / n) ** 0.6;
      out[at + i]! += (a(x) + b(x) * 0.55 + body(x, t) * 0.5) * env;
    }
  }
  return normalise(out, 0.5);
}
