import type { GameSim, PlayerSim } from '../combat/GameSim';
import type { RendererSettings } from '../contracts';
import { clamp, damp } from '../engine/math';
import { applyHomography, homography } from './calibration';

const ACTIONS: Record<string, string> = { KeyR: 'reload', Space: 'cover', ShiftLeft: 'dodge', ShiftRight: 'dodge', KeyA: 'dodge', KeyD: 'dodge', KeyQ: 'special', KeyE: 'next', Digit1: 'w0', Digit2: 'w1', Digit3: 'w2', Escape: 'pause', KeyP: 'pause' };
const DEAD = 0.14;

/**
 * Mouse, keyboard, gamepad, touch and light guns. Light guns (Sinden, Gun4IR and similar) present themselves as an
 * absolute mouse or a HID gamepad, so they arrive through the same two paths; `calibration` corrects their aim.
 */
export class Input {
  private readonly off: (() => void)[] = [];
  private readonly pads = new Map<number, { buttons: boolean[]; player: number }>();
  private coverKey = false; private coverPad = false;
  private readonly calib: number[] | null;
  onPause: () => void = () => {};
  /** True once a pad has been used; Blazor shows matching button prompts. */
  usingPad = false;

  constructor(private readonly host: HTMLElement, private readonly sim: GameSim, private readonly settings: RendererSettings, private readonly solo: boolean, private readonly local = 0) {
    this.calib = settings.calibration?.length === 8 ? homography(settings.calibration) : null;
    const on = <K extends keyof HTMLElementEventMap>(t: EventTarget, k: K, f: (e: HTMLElementEventMap[K]) => void) => { t.addEventListener(k, f as EventListener, { passive: false }); this.off.push(() => t.removeEventListener(k, f as EventListener)); };
    on(host, 'pointermove', (e) => { if (e.pointerType !== 'touch') { this.usingPad = false; this.aim(e); } });
    on(host, 'pointerdown', (e) => {
      const p = this.p1; if (!p) return;
      e.preventDefault(); this.aim(e);
      if (e.button === 2) { p.input.reload = true; return; }
      if (e.button === 0) {
        // Arcade habit: shooting outside the screen reloads. The outer rim stands in for "outside".
        if (e.pointerType !== 'touch' && this.offscreen(e)) { p.input.reload = true; return; }
        p.input.fire = true; p.input.pressed = true;
      }
    });
    on(window as unknown as HTMLElement, 'pointerup', (e) => { if (e.button === 0 && this.p1) this.p1.input.fire = false; });
    on(host, 'contextmenu', (e) => e.preventDefault());
    on(host, 'wheel', (e) => { e.preventDefault(); if (this.p1) this.p1.input.cycle = e.deltaY > 0 ? 1 : -1; });
    on(window as unknown as HTMLElement, 'keydown', (e) => { if (!e.repeat && ACTIONS[e.code]) { e.preventDefault(); this.action(ACTIONS[e.code]!, true); } });
    on(window as unknown as HTMLElement, 'keyup', (e) => { if (ACTIONS[e.code] === 'cover') this.coverKey = false; });
    on(window as unknown as HTMLElement, 'blur', () => { this.coverKey = false; for (const p of sim.players) p.input.fire = false; });
  }
  private get p1(): PlayerSim | undefined { return this.sim.players[this.local]; }

  private aim(e: PointerEvent): void {
    const r = this.host.getBoundingClientRect(), p = this.p1;
    if (!p) return;
    let u = (e.clientX - r.left) / r.width, v = (e.clientY - r.top) / r.height;
    if (this.calib) [u, v] = applyHomography(this.calib, u, v);
    p.input.x = clamp(u * 2 - 1, -1, 1); p.input.y = clamp(1 - v * 2, -1, 1);
  }
  private offscreen(e: PointerEvent): boolean { const r = this.host.getBoundingClientRect(), m = 2; return e.clientX <= r.left + m || e.clientX >= r.right - m || e.clientY <= r.top + m || e.clientY >= r.bottom - m; }

  /** Also called by the on-screen touch buttons. */
  action(name: string, down: boolean): void {
    const p = this.p1;
    if (!p) return;
    if (name === 'cover') { this.coverKey = down; return; }
    if (!down) return;
    if (name === 'reload') p.input.reload = true;
    else if (name === 'dodge') this.sim.tryDodge();
    else if (name === 'special') p.input.special = true;
    else if (name === 'next') p.input.cycle = 1;
    else if (name === 'prev') p.input.cycle = -1;
    else if (name === 'pause') this.onPause();
    else if (name[0] === 'w') { const i = Number(name[1]); if (i < p.weapons.length && i !== p.slot) p.input.cycle = i - p.slot; }
  }

  update(dt: number): void {
    this.coverPad = false;
    const list = navigator.getGamepads?.() ?? [];
    let next = this.solo || this.sim.players.length < 2 ? this.local : 1;
    for (const g of list) {
      if (!g?.connected) continue;
      let s = this.pads.get(g.index);
      if (!s) this.pads.set(g.index, (s = { buttons: [], player: Math.min(next, this.sim.players.length - 1) }));
      if (!this.solo) next = Math.min(next + 1, this.sim.players.length - 1);
      this.pad(g, s, dt);
    }
    this.sim.wantCover = this.coverKey || this.coverPad;
    // Look slightly towards the aim point: more peripheral view without giving up the rail.
    const n = this.sim.players.length, ax = this.sim.players.reduce((a, p) => a + p.input.x, 0) / n, ay = this.sim.players.reduce((a, p) => a + p.input.y, 0) / n;
    this.sim.rail.panX = damp(this.sim.rail.panX, ax, 4, dt); this.sim.rail.panY = damp(this.sim.rail.panY, ay, 4, dt);
  }

  private pad(g: Gamepad, s: { buttons: boolean[]; player: number }, dt: number): void {
    const p = this.sim.players[s.player]!, i = p.input, now = g.buttons.map((b) => b.pressed), hit = (k: number) => !!now[k] && !s.buttons[k];
    const ax = (k: number) => { const v = g.axes[k] ?? 0; return Math.abs(v) < DEAD ? 0 : (Math.abs(v) - DEAD) / (1 - DEAD) * Math.sign(v); };
    let x = ax(2) || ax(0), y = ax(3) || ax(1);
    if (x || y || now.some(Boolean)) this.usingPad = s.player === this.local;
    if (x || y) {
      const len = Math.hypot(x, y), curve = Math.min(1, len) ** 1.6 / (len || 1);
      x *= curve; y *= curve;
      const slow = this.assist(i.x, i.y);
      i.x = clamp(i.x + x * 2.1 * slow * this.settings.sensitivity * dt, -1, 1); i.y = clamp(i.y - y * 2.6 * slow * this.settings.sensitivity * dt, -1, 1);
    }
    const fire = !!now[7] || !!now[0];
    if (fire && !(s.buttons[7] || s.buttons[0])) i.pressed = true;
    if (fire || s.buttons[7] || s.buttons[0]) i.fire = fire;
    if (hit(2)) i.reload = true;
    if (hit(1)) this.sim.tryDodge();
    if (hit(5) || hit(3)) i.special = true;
    if (hit(15) || hit(12)) i.cycle = 1;
    if (hit(14) || hit(13)) i.cycle = -1;
    if (hit(9)) this.onPause();
    if (now[6] || now[4]) this.coverPad = true;
    s.buttons = now;
  }

  /** Sticks slow down over targets; strength comes from the settings and is 0 for leaderboard modes. */
  private assist(x: number, y: number): number {
    const k = this.settings.aimAssist;
    if (k <= 0) return 1;
    const cam = this.sim.rail.camera, v = cam.position.clone();
    for (const e of this.sim.enemies) {
      if (!e.hittable) continue;
      const z = e.zones[1]!;
      v.set(z.ax, z.ay, z.az).project(cam);
      if (v.z < 1 && Math.hypot((v.x - x) * cam.aspect, v.y - y) < 0.16) return 1 - 0.55 * k;
    }
    return 1;
  }
  rumble(strength: number, ms: number): void {
    for (const g of navigator.getGamepads?.() ?? []) void (g as Gamepad & { vibrationActuator?: { playEffect(t: string, p: object): Promise<unknown> } } | null)?.vibrationActuator?.playEffect('dual-rumble', { duration: ms, strongMagnitude: strength, weakMagnitude: strength * 0.6 }).catch(() => {});
  }
  dispose(): void { for (const f of this.off) f(); }
}
