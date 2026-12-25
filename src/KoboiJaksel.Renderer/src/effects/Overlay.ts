import { Vector3, type PerspectiveCamera } from 'three';
import type { GameSim } from '../combat/GameSim';

const css = (el: HTMLElement, s: Partial<CSSStyleDeclaration>) => Object.assign(el.style, s);
const COLORS = ['#ffffff', '#ffc814', '#54f0d8', '#ff6ab8'];

/** SVG crosshair shapes players can pick in the settings. */
const SHAPES: Record<string, string> = {
  classic: '<circle cx="24" cy="24" r="12"/><path d="M24 4v10M24 34v10M4 24h10M34 24h10"/><circle cx="24" cy="24" r="1.6" fill="currentColor"/>',
  dot: '<circle cx="24" cy="24" r="3.2" fill="currentColor"/>',
  cross: '<path d="M24 8v11M24 29v11M8 24h11M29 24h11"/>',
  target: '<circle cx="24" cy="24" r="17"/><circle cx="24" cy="24" r="8"/><circle cx="24" cy="24" r="1.8" fill="currentColor"/>',
};

/** DOM elements that must track the aim at display rate: crosshairs, hit markers and damage numbers. */
export class Overlay {
  readonly root = document.createElement('div');
  private readonly cross: HTMLElement[] = [];
  private readonly marks: HTMLElement[] = [];
  private readonly numbers: { el: HTMLElement; at: Vector3; age: number; drift: number }[] = [];
  private readonly spare: HTMLElement[] = [];
  private readonly v = new Vector3();
  private w = 1; private h = 1;
  private readonly kick: number[] = [];

  constructor(host: HTMLElement, players: number, shape: string) {
    this.root.className = 'kj-overlay';
    css(this.root, { position: 'absolute', inset: '0', overflow: 'hidden', pointerEvents: 'none', contain: 'strict' });
    this.root.setAttribute('aria-hidden', 'true');
    for (let i = 0; i < players; i++) {
      const svg = (body: string, size: number) => { const d = document.createElement('div'); d.innerHTML = `<svg viewBox="0 0 48 48" width="${size}" height="${size}" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" style="display:block;filter:drop-shadow(0 0 2px #000)">${body}</svg>`; css(d, { position: 'absolute', left: '0', top: '0', color: COLORS[i % 4]!, willChange: 'transform' }); this.root.append(d); return d; };
      this.cross.push(svg(SHAPES[shape] ?? SHAPES['classic']!, 48));
      const m = svg('<path d="M8 8l9 9M40 8l-9 9M8 40l9-9M40 40l-9-9"/>', 48); m.style.opacity = '0'; this.marks.push(m); this.kick.push(0);
    }
    for (let i = 0; i < 16; i++) { const e = document.createElement('div'); css(e, { position: 'absolute', left: '0', top: '0', font: '800 22px "Overpass Mono", monospace', textShadow: '0 2px 0 #14143a, 0 0 6px #14143a', willChange: 'transform, opacity', opacity: '0' }); this.root.append(e); this.spare.push(e); }
    host.append(this.root);
  }
  resize(w: number, h: number): void { this.w = w; this.h = h; }
  setShape(shape: string): void { this.cross.forEach((c) => { c.querySelector('svg')!.innerHTML = SHAPES[shape] ?? SHAPES['classic']!; }); }

  hit(player: number, head: boolean, dead: boolean): void {
    const m = this.marks[player];
    if (!m) return;
    m.style.color = dead ? '#ff2e4e' : head ? '#ffc814' : '#ffffff';
    m.getAnimations().forEach((a) => a.cancel());
    m.animate([{ opacity: 1 }, { opacity: 1, offset: 0.4 }, { opacity: 0 }], { duration: dead ? 340 : 200 });
  }
  shot(player: number): void { this.kick[player] = 1; }
  number(at: Vector3, value: string, color: string, big: boolean): void {
    const el = this.spare.pop();
    if (!el) return;
    el.textContent = value;
    css(el, { color, fontSize: big ? '32px' : '21px' });
    this.numbers.push({ el, at: at.clone(), age: 0, drift: (Math.random() - 0.5) * 50 });
  }

  update(dt: number, sim: GameSim, cam: PerspectiveCamera, visible: boolean): void {
    sim.players.forEach((p, i) => {
      const x = (p.input.x * 0.5 + 0.5) * this.w, y = (0.5 - p.input.y * 0.5) * this.h, k = (this.kick[i] = this.kick[i]! * Math.exp(-14 * dt));
      const c = this.cross[i]!;
      c.style.transform = `translate(${x - 24}px,${y - 24}px) scale(${1 + k * 0.35}) rotate(${p.weapon.reloading > 0 ? 45 : 0}deg)`;
      c.style.opacity = visible ? (sim.inCover ? '0.35' : '1') : '0';
      this.marks[i]!.style.transform = `translate(${x - 24}px,${y - 24}px)`;
    });
    for (let i = this.numbers.length - 1; i >= 0; i--) {
      const n = this.numbers[i]!;
      n.age += dt;
      if (n.age > 0.75) { n.el.style.opacity = '0'; this.spare.push(n.el); this.numbers.splice(i, 1); continue; }
      const p = this.v.copy(n.at).project(cam), k = n.age / 0.75;
      n.el.style.opacity = p.z < 1 ? String(1 - k * k) : '0';
      n.el.style.transform = `translate(${(p.x * 0.5 + 0.5) * this.w + n.drift * k}px,${(0.5 - p.y * 0.5) * this.h - 46 * Math.sqrt(k)}px) translate(-50%,-50%) scale(${1 + 0.5 * Math.max(0, 1 - k * 6)})`;
    }
  }
  dispose(): void { this.root.remove(); }
}
