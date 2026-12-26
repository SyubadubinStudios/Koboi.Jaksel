/**
 * Render 6 high-DPI social media marketing graphics for Koboi Jaksel into docs/marketing/.
 * Combines Rodin GPT Image Flare key art, authentic live WebGPU in-game screenshots,
 * and the game's exact Shrikhand / Overpass / Overpass Mono brand typography.
 */
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(__dirname, '../..');
const require = createRequire(path.join(root, 'tests/KoboiJaksel.E2E/package.json'));
const { chromium } = require('playwright');

const outDir = path.join(root, 'docs/marketing');
fs.mkdirSync(outDir, { recursive: true });

function dataUri(relPath, mime) {
  const buf = fs.readFileSync(path.join(root, relPath));
  return `data:${mime};base64,${buf.toString('base64')}`;
}

// Preload exact Koboi Jaksel fonts + key art + authentic in-game screenshots as base64 data URIs
const FONTS = {
  shrikhand: dataUri('src/KoboiJaksel.Blazor/wwwroot/assets/fonts/shrikhand-latin-400-normal.woff2', 'font/woff2'),
  overpass: dataUri('src/KoboiJaksel.Blazor/wwwroot/assets/fonts/overpass-latin-wght-normal.woff2', 'font/woff2'),
  mono: dataUri('src/KoboiJaksel.Blazor/wwwroot/assets/fonts/overpass-mono-latin-wght-normal.woff2', 'font/woff2'),
};

const ART = {
  hero: dataUri('docs/marketing/keyart/keyart_launch_hero.png', 'image/png'),
  weapons: dataUri('docs/marketing/keyart/keyart_weapons_showcase.png', 'image/png'),
  bosses: dataUri('docs/marketing/keyart/keyart_boss_rush.png', 'image/png'),
  nusantara: dataUri('docs/marketing/keyart/keyart_nusantara_journey.png', 'image/png'),
};

const SHOTS = {
  level01: dataUri('docs/img/level01.jpg', 'image/jpeg'),
  level03: dataUri('docs/img/level03.jpg', 'image/jpeg'),
  level04: dataUri('docs/img/level04.jpg', 'image/jpeg'),
  level09: dataUri('docs/img/level09.jpg', 'image/jpeg'),
  level14: dataUri('docs/img/level14.jpg', 'image/jpeg'),
  level18: dataUri('docs/img/level18.jpg', 'image/jpeg'),
  level21: dataUri('docs/img/level21.jpg', 'image/jpeg'),
  level23: dataUri('docs/img/level23.jpg', 'image/jpeg'),
  level30: dataUri('docs/img/level30.jpg', 'image/jpeg'),
  armory: dataUri('docs/img/armory.jpg', 'image/jpeg'),
  album: dataUri('docs/img/album.jpg', 'image/jpeg'),
  menu: dataUri('docs/img/menu.jpg', 'image/jpeg'),
  map: dataUri('docs/img/map.jpg', 'image/jpeg'),
  cabinet: dataUri('docs/img/cabinet.jpg', 'image/jpeg'),
  receipt: dataUri('docs/img/receipt.jpg', 'image/jpeg'),
  workshop: dataUri('docs/img/workshop.jpg', 'image/jpeg'),
};

const BASE_CSS = `
  @font-face { font-family: Shrikhand; src: url("${FONTS.shrikhand}") format("woff2"); font-display: block; }
  @font-face { font-family: Overpass; src: url("${FONTS.overpass}") format("woff2"); font-weight: 100 900; font-display: block; }
  @font-face { font-family: "Overpass Mono"; src: url("${FONTS.mono}") format("woff2"); font-weight: 300 700; font-display: block; }
  :root {
    --ink: #0f1130; --ink2: #171a46; --cloth: #f7f6ee; --blue: #1b3fa0;
    --pink: #ff2e7e; --yellow: #ffc814; --cyan: #54f0d8; --green: #22d37a;
    --paint: Shrikhand, serif; --body: Overpass, sans-serif; --mono: "Overpass Mono", monospace;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { width: 100%; height: 100%; overflow: hidden; background: var(--ink); font-family: var(--body); color: var(--cloth); -webkit-font-smoothing: antialiased; }
  .logo {
    font-family: var(--paint);
    color: var(--pink);
    -webkit-text-stroke: 10px #121236;
    paint-order: stroke fill;
    text-shadow: 5px 6px 0 var(--yellow), 0 14px 32px rgba(0,0,0,0.65);
    line-height: 0.94;
    letter-spacing: -0.01em;
  }
  .pill {
    display: inline-flex; align-items: center; gap: 8px;
    padding: 8px 16px 7px; border-radius: 999px;
    font-weight: 800; font-size: 15px; letter-spacing: 0.04em; text-transform: uppercase;
    border: 1.5px solid rgba(255,255,255,0.22);
    background: rgba(15, 17, 48, 0.82); backdrop-filter: blur(8px);
  }
  .pill.pink { background: var(--pink); color: #fff; border-color: #ff7ab0; box-shadow: 0 6px 20px rgba(255,46,126,0.45); }
  .pill.yellow { background: var(--yellow); color: #121236; border-color: #ffe888; }
  .pill.cyan { background: rgba(16, 40, 62, 0.88); color: var(--cyan); border-color: rgba(84,240,216,0.55); }
  .shot-frame {
    position: relative; overflow: hidden; border-radius: 12px;
    border: 2.5px solid rgba(255,255,255,0.28);
    box-shadow: 0 14px 34px rgba(4, 6, 22, 0.72);
    background: #0c0e24;
  }
  .shot-frame img { width: 100%; height: 100%; object-fit: cover; display: block; }
  .shot-cap {
    position: absolute; inset: auto 0 0 0;
    padding: 24px 14px 10px;
    background: linear-gradient(transparent, rgba(9, 10, 28, 0.92) 55%);
  }
  .shot-cap b { display: block; font-size: 16px; font-weight: 900; color: var(--yellow); letter-spacing: 0.02em; }
  .shot-cap span { display: block; font-size: 13px; font-weight: 600; color: #e8ecff; opacity: 0.92; margin-top: 2px; line-height: 1.25; }
  .cloth-strip {
    background: linear-gradient(180deg, #ffffff, #f2f1e6);
    color: var(--ink);
    border-top: 6px solid var(--blue);
    border-bottom: 6px solid var(--blue);
    box-shadow: 0 12px 32px rgba(4, 6, 22, 0.55);
  }
  .ingame-tag {
    position: absolute; top: 10px; left: 10px;
    padding: 4px 10px 3px; border-radius: 4px;
    background: rgba(15,17,48,0.88); border: 1px solid rgba(84,240,216,0.6);
    color: var(--cyan); font: 700 11px var(--mono); letter-spacing: 0.08em; text-transform: uppercase;
  }
`;

function wrap(w, h, body, extraCss = '') {
  return `<!doctype html><html><head><meta charset="utf-8"><style>${BASE_CSS}${extraCss}</style></head><body style="width:${w}px;height:${h}px;">${body}</body></html>`;
}

const POSTERS = [
  // 1. IG Feed 4:5 — Main Launch Poster (Hero Key Art + 3 Live In-Game Screenshots)
  {
    file: '01_ig_feed_launch.png',
    w: 1080,
    h: 1350,
    html: wrap(1080, 1350, `
      <div class="canvas">
        <img class="bg" src="${ART.hero}" />
        <div class="scrim-top"></div>
        <div class="scrim-bot"></div>

        <header class="top">
          <div class="eyebrow">
            <span class="pill yellow">GRATIS · OPEN SOURCE</span>
            <span class="pill cyan">UPGRADE 240 MODEL 3D PBR</span>
          </div>
          <h1 class="logo title">Koboi Jaksel</h1>
          <p class="tagline">Buka 24 jam. Tutup kalau setannya habis.</p>
        </header>

        <section class="deck">
          <div class="deck-head">
            <span class="label">CUPLIKAN IN-GAME ASLI · WEBGPU 3D PBR</span>
            <span class="studio">Syubadubin Studios</span>
          </div>
          <div class="shots3">
            <div class="shot-frame" style="border-color: rgba(255, 200, 20, 0.7);">
              <img src="${SHOTS.level01}" />
              <div class="shot-cap">
                <b>Bab 1 · Sudirman</b>
                <span>Lawan Raja Macet & angkot liar</span>
              </div>
            </div>
            <div class="shot-frame" style="border-color: rgba(255, 46, 126, 0.7);">
              <img src="${SHOTS.level04}" />
              <div class="shot-cap">
                <b>Bab 2 · Pasar Malam</b>
                <span>Komidi putar & badut angker</span>
              </div>
            </div>
            <div class="shot-frame" style="border-color: rgba(84, 240, 216, 0.7);">
              <img src="${SHOTS.level30}" />
              <div class="shot-cap">
                <b>Bab 10 · Finale Glitch</b>
                <span>Duel CEO Kacau Abadi</span>
              </div>
            </div>
          </div>

          <div class="stats">
            <div><b>30</b><span>Level & Boss</span></div>
            <div><b>12</b><span>Senjata Lokal</span></div>
            <div><b>2–4</b><span>Co-op Online</span></div>
            <div><b>FREE</b><span>Win · Mac · Linux · Web</span></div>
          </div>
        </section>
      </div>
    `, `
      .canvas { position: relative; width: 1080px; height: 1350px; overflow: hidden; display: flex; flex-direction: column; justify-content: space-between; background: #0a0c24; }
      .bg { position: absolute; left: 0; top: 185px; width: 100%; height: 830px; object-fit: cover; object-position: center 8%; }
      .scrim-top { position: absolute; inset: 0 0 auto 0; height: 295px; background: linear-gradient(180deg, #0a0c24 0%, #0a0c24 58%, rgba(10,12,36,0.45) 82%, transparent 100%); }
      .scrim-bot { position: absolute; inset: auto 0 0 0; height: 470px; background: linear-gradient(180deg, transparent 0%, rgba(10,12,36,0.88) 25%, #0a0c24 44%); }
      .top { position: relative; z-index: 2; padding: 30px 46px 0; text-align: center; }
      .eyebrow { display: flex; justify-content: center; gap: 12px; margin-bottom: 10px; }
      .title { font-size: 106px; -webkit-text-stroke: 12px #121236; text-shadow: 6px 8px 0 var(--yellow), 0 18px 40px rgba(0,0,0,0.85); }
      .tagline { margin-top: 8px; font-size: 22px; font-weight: 800; color: #fff; text-shadow: 0 3px 16px rgba(0,0,0,0.95); letter-spacing: 0.01em; }
      .deck { position: relative; z-index: 2; padding: 0 40px 32px; display: flex; flex-direction: column; gap: 14px; }
      .deck-head { display: flex; justify-content: space-between; align-items: center; }
      .label { font: 700 14px var(--mono); color: var(--cyan); letter-spacing: 0.1em; }
      .studio { font-size: 15px; font-weight: 800; color: #c7d0ff; }
      .shots3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; height: 195px; }
      .stats {
        display: grid; grid-template-columns: 1fr 1fr 1fr 1.6fr; gap: 12px;
        background: linear-gradient(90deg, rgba(27,63,160,0.48), rgba(255,46,126,0.32));
        border: 2px solid rgba(255,200,20,0.48); border-radius: 14px; padding: 14px 18px;
      }
      .stats > div { text-align: center; border-right: 1px solid rgba(255,255,255,0.16); padding-right: 8px; }
      .stats > div:last-child { border-right: 0; padding-right: 0; }
      .stats b { display: block; font-family: var(--paint); font-size: 30px; color: var(--yellow); line-height: 1.05; }
      .stats span { display: block; font-size: 13px; font-weight: 800; color: #eef1ff; margin-top: 3px; text-transform: uppercase; letter-spacing: 0.04em; }
    `),
  },

  // 2. IG Carousel / Feed 4:5 — 10 Chapters Across Nusantara (6 In-Game Biome Screenshots)
  {
    file: '02_ig_carousel_nusantara.png',
    w: 1080,
    h: 1350,
    html: wrap(1080, 1350, `
      <div class="canvas">
        <header class="hero-band">
          <img src="${ART.nusantara}" />
          <div class="hero-scrim"></div>
          <div class="hero-copy">
            <span class="pill pink">10 BAB · 30 LEVEL CERITA</span>
            <h1>Jelajah <span>Nusantara</span> Penuh Aksi &amp; Mistis</h1>
            <p>Dari macet Sudirman, Keraton Jawa, senja Pura Bali, tambang Kalimantan, terumbu Bunaken sampai puncak es Papua — kini dengan 240 model 3D PBR halus.</p>
          </div>
        </header>

        <main class="grid6">
          <div class="shot-frame">
            <img src="${SHOTS.level01}" />
            <span class="ingame-tag">BAB 1 · JAKARTA</span>
            <div class="shot-cap"><b>Macet Total Sudirman</b><span>Raja Macet, angkot &amp; Monas</span></div>
          </div>
          <div class="shot-frame">
            <img src="${SHOTS.level09}" />
            <span class="ingame-tag">BAB 3 · JAWA</span>
            <div class="shot-cap"><b>Keraton Bayangan</b><span>Raja Wayang Hitam &amp; Joglo</span></div>
          </div>
          <div class="shot-frame">
            <img src="${SHOTS.level14}" />
            <span class="ingame-tag">BAB 5 · BALI</span>
            <div class="shot-cap"><b>Desa &amp; Pura Bali</b><span>Penjor, Meru, Leak &amp; Topeng</span></div>
          </div>
          <div class="shot-frame">
            <img src="${SHOTS.level18}" />
            <span class="ingame-tag">BAB 6 · KALIMANTAN</span>
            <div class="shot-cap"><b>Tambang Raksasa</b><span>Boss Excavator Titan 3 fase</span></div>
          </div>
          <div class="shot-frame">
            <img src="${SHOTS.level21}" />
            <span class="ingame-tag">BAB 7 · SULAWESI</span>
            <div class="shot-cap"><b>Bawah Laut Bunaken</b><span>Golem karang &amp; reruntuhan</span></div>
          </div>
          <div class="shot-frame">
            <img src="${SHOTS.level23}" />
            <span class="ingame-tag">BAB 8 · PAPUA</span>
            <div class="shot-cap"><b>Glasier Puncak Jaya</b><span>Roh badai &amp; kristal es</span></div>
          </div>
        </main>

        <footer class="foot">
          <div class="logo mini">Koboi Jaksel</div>
          <div class="foot-r">
            <b>Rute rahasia &amp; suvenir tersembunyi di setiap bab</b>
            <span>Gratis di Windows · macOS · Linux · WebGPU / WebGL2</span>
          </div>
        </footer>
      </div>
    `, `
      .canvas { width: 1080px; height: 1350px; background: #0d0f2b; display: flex; flex-direction: column; overflow: hidden; }
      .hero-band { position: relative; height: 318px; overflow: hidden; flex: none; border-bottom: 4px solid var(--yellow); }
      .hero-band img { width: 100%; height: 100%; object-fit: cover; object-position: center 42%; }
      .hero-scrim { position: absolute; inset: 0; background: linear-gradient(180deg, rgba(13,15,43,0.42) 0%, rgba(13,15,43,0.92) 100%); }
      .hero-copy { position: absolute; inset: auto 42px 20px 42px; }
      .hero-copy h1 { font-family: var(--paint); font-size: 46px; line-height: 1.05; margin-top: 10px; color: #fff; text-shadow: 0 5px 18px rgba(0,0,0,0.85); }
      .hero-copy h1 span { color: var(--yellow); }
      .hero-copy p { margin-top: 8px; font-size: 17px; font-weight: 600; color: #dde3ff; line-height: 1.38; max-width: 960px; }
      .grid6 { flex: 1; min-height: 0; padding: 20px 36px 16px; display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: repeat(3, minmax(0, 1fr)); gap: 14px; }
      .foot {
        flex: none; padding: 14px 40px 18px; background: #141740; border-top: 2px solid rgba(255,255,255,0.14);
        display: flex; align-items: center; justify-content: space-between;
      }
      .mini { font-size: 40px; -webkit-text-stroke: 6px #0d0f2b; text-shadow: 3px 4px 0 var(--yellow); }
      .foot-r { text-align: right; }
      .foot-r b { display: block; font-size: 17px; color: var(--yellow); font-weight: 800; }
      .foot-r span { display: block; font-size: 14px; color: #bac6ff; font-weight: 600; margin-top: 2px; }
    `),
  },

  // 3. IG Feed 4:5 — 12 Weapons & 30 Bosses Showcase (Weapon Key Art + Armory & Album In-Game Screenshots)
  {
    file: '03_ig_feed_senjata_boss.png',
    w: 1080,
    h: 1350,
    html: wrap(1080, 1350, `
      <div class="canvas">
        <div class="top-art">
          <img src="${ART.weapons}" />
          <div class="art-scrim"></div>
          <div class="art-head">
            <span class="pill yellow">ARSENAL KHAS INDONESIA</span>
            <h1><span>12 Senjata Lokal.</span> 30 Boss Epik.</h1>
          </div>
          <div class="art-tags">
            <span>Bang Jago</span>
            <span>Keris Plasma</span>
            <span>Seblak Inferno</span>
            <span>Es Cendol Freeze</span>
            <span>Sate Lightning</span>
            <span>Angkot Launcher</span>
            <span>Rendang Cannon</span>
            <span>Sambal Nuklir</span>
          </div>
        </div>

        <section class="lower">
          <div class="pair">
            <div class="card">
              <div class="shot-frame" style="height: 276px; border-color: rgba(84,240,216,0.65);">
                <img src="${SHOTS.armory}" style="object-fit: contain; background: #14143a;" />
                <span class="ingame-tag">IN-GAME · WARUNG SENJATA</span>
              </div>
              <div class="card-copy">
                <h3>Upgrade 7 Jalur &amp; Custom Warna</h3>
                <p>Baja pamor Keris Plasma sampai peluncur angkot—atur damage, akurasi, reload, efek elemen &amp; warna favoritmu.</p>
              </div>
            </div>
            <div class="card">
              <div class="shot-frame" style="height: 276px; border-color: rgba(255,46,126,0.7);">
                <img src="${SHOTS.album}" style="object-fit: contain; background: #14143a;" />
                <span class="ingame-tag">IN-GAME · ALBUM BOSS</span>
              </div>
              <div class="card-copy">
                <h3>30 Boss 3 Fase + Perfect Shot</h3>
                <p>Koleksi Ondel-Ondel Titan, Pocong Sultan, Ratu Leak, Naga Toba &amp; Mecha Orangutan di Album 3D interaktif.</p>
              </div>
            </div>
          </div>

          <div class="cta-bar">
            <div class="logo mini">Koboi Jaksel</div>
            <div class="pill pink" style="font-size: 16px; padding: 11px 22px;">GRATIS · MAIN DI PC &amp; BROWSER</div>
          </div>
        </section>
      </div>
    `, `
      .canvas { width: 1080px; height: 1350px; background: #0c0e28; display: flex; flex-direction: column; overflow: hidden; }
      .top-art { position: relative; height: 700px; overflow: hidden; flex: none; border-bottom: 4px solid var(--pink); background: #070812; }
      .top-art img { position: absolute; left: 0; top: 96px; width: 100%; height: 540px; object-fit: cover; object-position: center; }
      .art-scrim { position: absolute; inset: 0; background: linear-gradient(180deg, #070812 0%, rgba(7,8,18,0.88) 18%, transparent 32%, transparent 72%, rgba(10,12,32,0.96) 94%); }
      .art-head { position: absolute; top: 24px; left: 32px; right: 32px; text-align: center; }
      .art-head h1 { font-family: var(--paint); font-size: 51px; color: #fff; margin-top: 10px; line-height: 1.05; white-space: nowrap; text-shadow: 0 6px 22px rgba(0,0,0,0.9); }
      .art-head h1 span { color: var(--yellow); }
      .art-tags { position: absolute; bottom: 18px; left: 56px; right: 56px; display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; }
      .art-tags span {
        text-align: center; padding: 6px 10px 5px; border-radius: 999px;
        background: rgba(15,17,48,0.9); border: 1.5px solid rgba(255,200,20,0.55);
        font-size: 13px; font-weight: 800; color: #fff4c4; white-space: nowrap;
      }
      .lower { flex: 1; padding: 24px 38px 24px; display: flex; flex-direction: column; justify-content: space-between; }
      .pair { display: grid; grid-template-columns: 1fr 1fr; gap: 22px; }
      .card { display: flex; flex-direction: column; gap: 14px; }
      .card-copy h3 { font-size: 22px; font-weight: 900; color: var(--yellow); line-height: 1.2; }
      .card-copy p { font-size: 16px; font-weight: 500; color: #d5dcff; line-height: 1.45; margin-top: 6px; }
      .cta-bar {
        display: flex; align-items: center; justify-content: space-between;
        padding-top: 16px; border-top: 2px solid rgba(255,255,255,0.12);
      }
      .mini { font-size: 46px; -webkit-text-stroke: 7px #0c0e28; text-shadow: 3px 4px 0 var(--yellow); }
    `),
  },

  // 4. Vertical 9:16 — IG Story / TikTok / Reels Cover
  {
    file: '04_ig_story_reels.png',
    w: 1080,
    h: 1920,
    html: wrap(1080, 1920, `
      <div class="canvas">
        <img class="bg" src="${ART.bosses}" />
        <div class="scrim-t"></div>
        <div class="scrim-b"></div>

        <header class="story-top">
          <span class="pill yellow">LIGHT-GUN RAIL SHOOTER INDONESIA</span>
          <h1 class="logo story-logo">Koboi Jaksel</h1>
          <div class="hook">MACETNYA PUNYA RAJA.<br/>MINIMARKETNYA BERHANTU.</div>
        </header>

        <section class="story-bot">
          <div class="glass-panel">
            <div class="gp-head">
              <span class="tag-mono">GAMEPLAY ASLI · 100% 3D PBR WEBGPU</span>
              <span class="tag-free">GRATIS</span>
            </div>
            <div class="gp-shots">
              <div class="shot-frame" style="height: 230px; border-color: rgba(255,200,20,0.75);">
                <img src="${SHOTS.level18}" />
                <div class="shot-cap"><b>30 Boss 3 Fase</b><span>Excavator Titan, Raja Macet &amp; CEO</span></div>
              </div>
              <div class="shot-frame" style="height: 230px; border-color: rgba(255,46,126,0.75);">
                <img src="${SHOTS.receipt}" />
                <div class="shot-cap"><b>Struk Skor Lunas SS</b><span>Akurasi, combo &amp; warga selamat</span></div>
              </div>
            </div>
            <div class="gp-bullets">
              <span>30 Level · 10 Bab Nusantara</span>
              <span>12 Senjata Lokal Unik</span>
              <span>Co-op 2–4 Pemain &amp; Mode Ding-Dong</span>
            </div>
          </div>

          <div class="story-cta">
            <div class="cta-btn">UNDUH &amp; MAIN GRATIS SEKARANG</div>
            <p>Windows · macOS · Linux · Browser WebGPU / WebGL2<br/>Syubadubin Studios · Open Source (MIT)</p>
          </div>
        </section>
      </div>
    `, `
      .canvas { position: relative; width: 1080px; height: 1920px; overflow: hidden; display: flex; flex-direction: column; justify-content: space-between; }
      .bg { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; object-position: center 30%; }
      .scrim-t { position: absolute; inset: 0 0 auto 0; height: 540px; background: linear-gradient(180deg, rgba(10,11,34,0.95) 0%, rgba(10,11,34,0.68) 55%, transparent 100%); }
      .scrim-b { position: absolute; inset: auto 0 0 0; height: 820px; background: linear-gradient(180deg, transparent 0%, rgba(10,11,34,0.86) 24%, #0b0d28 52%); }
      .story-top { position: relative; z-index: 2; padding: 115px 48px 0; text-align: center; }
      .story-logo { font-size: 114px; margin-top: 18px; -webkit-text-stroke: 13px #121236; text-shadow: 6px 8px 0 var(--yellow), 0 18px 40px rgba(0,0,0,0.85); }
      .hook {
        display: inline-block; margin-top: 22px; padding: 12px 26px;
        background: rgba(15,17,48,0.86); border: 2px solid var(--pink); border-radius: 10px;
        font-size: 27px; font-weight: 900; color: #fff; line-height: 1.24; letter-spacing: 0.03em;
        box-shadow: 0 10px 28px rgba(0,0,0,0.6);
      }
      .story-bot { position: relative; z-index: 2; padding: 0 42px 120px; display: flex; flex-direction: column; gap: 22px; }
      .glass-panel {
        background: rgba(17, 20, 56, 0.88); backdrop-filter: blur(12px);
        border: 2px solid rgba(255,255,255,0.2); border-radius: 18px; padding: 22px;
        box-shadow: 0 20px 50px rgba(0,0,0,0.7);
      }
      .gp-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px; }
      .tag-mono { font: 700 14px var(--mono); color: var(--cyan); letter-spacing: 0.08em; }
      .tag-free { background: var(--green); color: #091d12; font-weight: 900; font-size: 13px; padding: 4px 12px; border-radius: 999px; }
      .gp-shots { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
      .gp-bullets { display: flex; flex-wrap: wrap; justify-content: center; gap: 10px; margin-top: 16px; }
      .gp-bullets span { background: rgba(255,255,255,0.08); border: 1px solid rgba(255,200,20,0.4); color: #fff2be; font-size: 15px; font-weight: 800; padding: 7px 14px; border-radius: 8px; }
      .story-cta { text-align: center; }
      .cta-btn {
        display: block; width: 100%; padding: 22px 24px 20px; border-radius: 14px;
        background: linear-gradient(90deg, #ff2e7e, #ff5652); color: #fff;
        font-size: 26px; font-weight: 900; letter-spacing: 0.04em;
        box-shadow: 0 8px 0 #9c0d45, 0 18px 38px rgba(255,46,126,0.5);
      }
      .story-cta p { margin-top: 18px; font-size: 17px; font-weight: 700; color: #c7d1ff; line-height: 1.45; }
    `),
  },

  // 5. Landscape 16:9 — X / Twitter / Facebook / YouTube Thumbnail Banner
  {
    file: '05_x_twitter_banner.png',
    w: 1600,
    h: 900,
    html: wrap(1600, 900, `
      <div class="canvas">
        <img class="bg" src="${ART.nusantara}" />
        <div class="scrim-l"></div>

        <section class="left">
          <div class="eyebrow">
            <span class="pill yellow">GRATIS · OPEN SOURCE</span>
            <span class="pill cyan">240 MODEL 3D PBR</span>
          </div>
          <h1 class="logo x-logo">Koboi Jaksel</h1>
          <p class="lead">
            <b>Light-gun rail shooter</b> pertama bertema aksi, komedi, horor &amp; mitologi Nusantara. Hadapi Raja Macet, minimarket berhantu, hingga CEO Kacau Abadi!
          </p>
          <div class="chips">
            <span>30 Level &amp; 30 Boss 3 Fase</span>
            <span>12 Senjata Lokal</span>
            <span>Co-op 2–4 Pemain Online</span>
            <span>Mode Ding-Dong &amp; Light-Gun</span>
            <span>Bengkel Level</span>
          </div>
          <div class="x-foot">
            <span class="cta">Windows · macOS · Linux · WebGPU</span>
            <span class="by">Syubadubin Studios · Ariana Mischa Fadhila &amp; Raihanna Feyza Jasmine</span>
          </div>
        </section>

        <section class="right">
          <div class="right-label">CUPLIKAN IN-GAME ASLI (WEBGPU)</div>
          <div class="shot-frame main-shot">
            <img src="${SHOTS.level01}" />
            <div class="shot-cap"><b>Sudirman — Boss Raja Macet</b><span>Grafis 3D PBR halus di WebGPU &amp; WebGL2</span></div>
          </div>
          <div class="sub-shots">
            <div class="shot-frame">
              <img src="${SHOTS.level09}" />
              <div class="shot-cap"><b>Keraton Wayang</b><span>10 Bab Nusantara</span></div>
            </div>
            <div class="shot-frame">
              <img src="${SHOTS.level30}" />
              <div class="shot-cap"><b>CEO Kacau Abadi</b><span>Finale 3 Fase</span></div>
            </div>
          </div>
        </section>
      </div>
    `, `
      .canvas { position: relative; width: 1600px; height: 900px; overflow: hidden; display: grid; grid-template-columns: 1.04fr 0.96fr; align-items: center; }
      .bg { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; object-position: center; }
      .scrim-l { position: absolute; inset: 0; background: linear-gradient(90deg, rgba(10,12,34,0.96) 0%, rgba(10,12,34,0.88) 46%, rgba(10,12,34,0.52) 100%); }
      .left { position: relative; z-index: 2; padding: 48px 34px 48px 62px; display: flex; flex-direction: column; gap: 22px; }
      .eyebrow { display: flex; gap: 12px; }
      .x-logo { font-size: 104px; -webkit-text-stroke: 12px #121236; text-shadow: 6px 8px 0 var(--yellow), 0 18px 36px rgba(0,0,0,0.8); }
      .lead { font-size: 24px; line-height: 1.45; color: #eaefff; font-weight: 600; max-width: 700px; }
      .lead b { color: var(--yellow); font-weight: 900; }
      .chips { display: flex; flex-wrap: wrap; gap: 10px; max-width: 720px; }
      .chips span { padding: 9px 16px 8px; border-radius: 8px; background: rgba(255,255,255,0.1); border: 1.5px solid rgba(255,255,255,0.22); font-size: 16px; font-weight: 800; color: #fff; }
      .x-foot { margin-top: 8px; display: flex; flex-direction: column; gap: 8px; }
      .cta { display: inline-block; align-self: flex-start; padding: 12px 22px 10px; border-radius: 8px; background: var(--pink); color: #fff; font-size: 19px; font-weight: 900; letter-spacing: 0.03em; box-shadow: 0 5px 0 #9c0d45; }
      .by { font-size: 15px; font-weight: 700; color: #bac6ff; }
      .right { position: relative; z-index: 2; padding: 42px 58px 42px 18px; display: flex; flex-direction: column; gap: 16px; }
      .right-label { font: 700 14px var(--mono); color: var(--cyan); letter-spacing: 0.1em; text-align: right; }
      .main-shot { height: 425px; border-color: rgba(255,200,20,0.8); }
      .sub-shots { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; height: 265px; }
    `),
  },

  // 6. Square 1:1 — Arcade, Co-op, Cabinet Mode & Receipt Features Bento
  {
    file: '06_ig_square_fitur_coop.png',
    w: 1080,
    h: 1080,
    html: wrap(1080, 1080, `
      <div class="canvas">
        <header class="cloth-strip head-bar">
          <div>
            <div class="eyebrow-dark">BUKAN CUMA MODE CERITA!</div>
            <h1 class="sq-title">Arcade, Co-op &amp; Mode Ding-Dong</h1>
          </div>
          <div class="logo sq-logo">Koboi Jaksel</div>
        </header>

        <main class="bento">
          <div class="bcard" style="border-color: rgba(255,200,20,0.75);">
            <div class="bshot"><img src="${SHOTS.menu}" /><span class="ingame-tag">4 KARAKTER · 2 BAHASA</span></div>
            <div class="bcopy"><b>Menu Spanduk Pecel Lele</b><span>Jaka, Citra, Udin &amp; Rara dengan jurus spesial unik</span></div>
          </div>
          <div class="bcard" style="border-color: rgba(255,46,126,0.75);">
            <div class="bshot"><img src="${SHOTS.cabinet}" /><span class="ingame-tag">ARCADE &amp; LIGHT-GUN</span></div>
            <div class="bcopy"><b>Mode Ding-Dong Klasik</b><span>Koin, countdown continue, support Sinden &amp; Gun4IR</span></div>
          </div>
          <div class="bcard" style="border-color: rgba(84,240,216,0.75);">
            <div class="bshot"><img src="${SHOTS.receipt}" /><span class="ingame-tag">STRUK BELANJA SKOR</span></div>
            <div class="bcopy"><b>Rank "Lunas SS" &amp; 24 Tantangan</b><span>Score Attack, Boss Rush, Survival &amp; Daily Glitch</span></div>
          </div>
          <div class="bcard" style="border-color: rgba(34,211,122,0.75);">
            <div class="bshot"><img src="${SHOTS.workshop}" /><span class="ingame-tag">BENGKEL LEVEL &amp; CO-OP</span></div>
            <div class="bcopy"><b>Mabar 2–4 Pemain &amp; Editor</b><span>Main satu layar, online room code, rakit level JSON</span></div>
          </div>
        </main>

        <footer class="sq-foot">
          <span><b>Gratis &amp; Open Source (MIT)</b> · Windows · macOS · Linux · Web</span>
          <span class="st">Syubadubin Studios</span>
        </footer>
      </div>
    `, `
      .canvas {
        width: 1080px; height: 1080px; display: flex; flex-direction: column; overflow: hidden;
        background: radial-gradient(circle at 20% 20%, #1d225c 0%, #0d0f2b 65%);
      }
      .head-bar { flex: none; padding: 20px 36px 18px; display: flex; align-items: center; justify-content: space-between; }
      .eyebrow-dark { font: 800 13px var(--mono); color: var(--blue); letter-spacing: 0.1em; }
      .sq-title { font-family: var(--paint); font-size: 36px; color: var(--ink); line-height: 1.08; margin-top: 3px; }
      .sq-logo { font-size: 46px; -webkit-text-stroke: 7px #121236; text-shadow: 3px 4px 0 var(--yellow); }
      .bento { flex: 1; min-height: 0; padding: 24px 32px 20px; display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: 1fr 1fr; gap: 20px; }
      .bcard {
        display: flex; flex-direction: column; overflow: hidden; border-radius: 14px;
        background: #141740; border: 2.5px solid rgba(255,255,255,0.25);
        box-shadow: 0 14px 32px rgba(4,6,22,0.65);
      }
      .bshot { position: relative; width: 100%; height: 274px; background: #0c0e24; overflow: hidden; flex: none; }
      .bshot img { width: 100%; height: 100%; object-fit: contain; display: block; }
      .bcopy { flex: 1; padding: 14px 18px; display: flex; flex-direction: column; justify-content: center; background: #141740; border-top: 1px solid rgba(255,255,255,0.1); }
      .bcopy b { font-size: 20px; font-weight: 900; color: var(--yellow); line-height: 1.2; }
      .bcopy span { font-size: 14px; font-weight: 600; color: #dbe2ff; margin-top: 4px; line-height: 1.3; }
      .sq-foot {
        flex: none; padding: 16px 36px 20px; background: #141740; border-top: 2px solid rgba(255,255,255,0.12);
        display: flex; justify-content: space-between; align-items: center; font-size: 16px; color: #d6deff;
      }
      .sq-foot b { color: var(--yellow); }
      .sq-foot .st { font-weight: 900; color: var(--pink); }
    `),
  },
];

const browser = await chromium.launch({ channel: 'chrome' });
try {
  for (const p of POSTERS) {
    const page = await browser.newPage({ viewport: { width: p.w, height: p.h }, deviceScaleFactor: 1 });
    await page.setContent(p.html, { waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready);
    const outPath = path.join(outDir, p.file);
    await page.screenshot({ path: outPath, type: 'png' });
    await page.close();
    const kb = Math.round(fs.statSync(outPath).size / 1024);
    console.log(`Marketing asset rendered: docs/marketing/${p.file} (${p.w}x${p.h}, ${kb} KB)`);
  }
} finally {
  await browser.close();
}
process.exit(0);
