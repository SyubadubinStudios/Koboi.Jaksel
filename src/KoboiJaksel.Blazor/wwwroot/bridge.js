// Thin adapter between Blazor and the renderer bundle, plus the few browser features the menus need.
import { TARGETS, create, homography } from './game/koboi.js';

const base = new URL('./assets', import.meta.url).href;
let game = null, pads = 0, held = '';

export async function boot(host, net, settings) {
  game = await create(host, net, settings, base);
  window.koboi = game; // for end-to-end tests and the console
  document.addEventListener('click', onClick, true);
  document.addEventListener('keydown', onKey);
  pads = setInterval(pollPad, 60);
  return game.backend;
}
export const start = (config, coop) => game.startMission(config, coop ?? undefined);
export const stop = () => game.stop();
export const pause = (on) => game.pause(on);
export const revive = () => game.revive();
export const action = (name, down) => game.action(name, down);
export const difficulty = (json) => game.setDifficulty(json);
export const apply = (json) => game.applySettings(json);
export const sound = (name) => game.sound(name);
export const voice = (key, speaker, letters) => game.voice(key, speaker, letters);
export const music = (theme) => { void game.menuMusic(theme); };
export const preview = (kind, model, rig, height, silhouette) => game.showPreview(kind, model, rig, height, silhouette);
export const hidePreview = () => game.hidePreview();
export const page = (lang, still) => { document.documentElement.lang = lang; document.documentElement.classList.toggle('kj-still', still); };
export const fullscreen = () => (document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen()).catch(() => {});
export const viewport = () => [innerWidth, innerHeight];
export const calibrate = (points) => homography(points);
export { TARGETS };
export function download(name, text) {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([text], { type: 'application/json' }));
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
export function dispose() { clearInterval(pads); document.removeEventListener('click', onClick, true); document.removeEventListener('keydown', onKey); game?.dispose(); game = null; }

const playing = () => !!document.querySelector('.hud:not(.hud-idle)') && !document.querySelector('.sheet');
function onClick(e) {
  const b = e.target.closest?.('button, [role=button], a');
  if (b && !b.disabled) game?.sound(b.dataset.sound ?? (b.classList.contains('back') ? 'back' : 'click'));
}

// Arrow keys and gamepads move focus to the nearest control in that direction, so the menus work without a mouse.
const FOCUSABLE = 'button:not(:disabled), a[href], input:not(:disabled), select:not(:disabled), textarea, [tabindex="0"]';
const DIR = { ArrowUp: [0, -1], ArrowDown: [0, 1], ArrowLeft: [-1, 0], ArrowRight: [1, 0] };
function move([dx, dy]) {
  const scope = document.querySelector('.sheet') ?? document, all = [...scope.querySelectorAll(FOCUSABLE)].filter((n) => n.offsetParent !== null);
  const from = document.activeElement;
  if (!all.length) return;
  if (!from || from === document.body || !all.includes(from)) { all[0].focus(); return; }
  const a = from.getBoundingClientRect(), ax = a.left + a.width / 2, ay = a.top + a.height / 2;
  // Sideways distance is the gap between edges, so a wide button is directly above everything it covers; ties go to the aligned edge.
  const gap = (a0, a1, b0, b1) => Math.max(0, b0 - a1, a0 - b1);
  let best = null, score = Infinity;
  for (const n of all) {
    if (n === from) continue;
    const r = n.getBoundingClientRect(), x = r.left + r.width / 2 - ax, y = r.top + r.height / 2 - ay, along = x * dx + y * dy;
    const across = dy ? gap(a.left, a.right, r.left, r.right) + Math.abs(a.left - r.left) * 0.08 : gap(a.top, a.bottom, r.top, r.bottom) + Math.abs(ay - r.top - r.height / 2) * 0.3;
    if (along < 4) continue;
    const s = along + across * 2.4;
    if (s < score) { score = s; best = n; }
  }
  if (best) { best.focus(); best.scrollIntoView({ block: 'nearest', inline: 'nearest' }); game?.sound('hover'); }
}
function onKey(e) {
  if (playing() || !DIR[e.key]) return;
  const t = e.target, text = t.matches?.('textarea, select, input:not([type=checkbox]):not([type=radio]):not([type=range])'), range = t.matches?.('input[type=range]');
  if (text || (range && DIR[e.key][1] === 0)) return;
  e.preventDefault();
  move(DIR[e.key]);
}
function pollPad() {
  if (playing()) { held = ''; return; }
  const p = navigator.getGamepads?.().find((g) => g?.connected);
  if (!p) return;
  const on = (i) => p.buttons[i]?.pressed, x = p.axes[0] ?? 0, y = p.axes[1] ?? 0;
  const now = on(12) || y < -0.6 ? 'ArrowUp' : on(13) || y > 0.6 ? 'ArrowDown' : on(14) || x < -0.6 ? 'ArrowLeft' : on(15) || x > 0.6 ? 'ArrowRight' : on(0) ? 'ok' : on(1) ? 'back' : '';
  if (now === held) return;
  held = now;
  if (DIR[now]) move(DIR[now]);
  else if (now === 'ok') document.activeElement?.click?.();
  else if (now === 'back') document.querySelector('.back')?.click();
}
