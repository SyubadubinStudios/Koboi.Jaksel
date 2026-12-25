# K O B O I JAKSEL — Game Design Document

> **Catatan:** Judul resmi: **Koboi Jaksel**. 3D first-person light-gun shooter dengan aksi, komedi, horor, dan mitologi Indonesia.

## 1. Identitas Game

- **Judul:** Koboi Jaksel
- **Tagline:** *Trigger Happy, Jakarta Crazy!*
- **Genre:** 3D first-person light-gun / on-rails arcade shooter
- **Inspirasi:** Time Crisis, The House of the Dead, Virtua Cop, Point Blank
- **Platform:** Windows, Linux, macOS, Web (sesuai kemampuan host/browser)
- **Teknologi:** .NET 10, C#, Blazor Hybrid, WPF (Windows), Photino (desktop lintas platform), Three.js, TypeScript
- **Target visual:** AAA cinematic dengan VFX spektakuler; 60 FPS sebagai baseline, 120 FPS sebagai target mode kompetitif
- **Mode:** Single-player, local co-op, online co-op, arcade, boss rush, survival
- **Konten rencana:** 10 chapter, 30 level utama, 20+ tantangan arcade
- **Model bisnis:** Premium + cosmetic DLC tanpa pay-to-win

## 2. Premis Cerita

Fenomena **Nusantara Glitch** membuat urban legend, mitologi, benda sehari-hari, dan rumor menjadi nyata. Perusahaan misterius **PT. Kacau Abadi** berada di balik eksperimen yang gagal. Seorang koboi metropolitan Jaksel, **Jaka Satria**, secara absurd direkrut untuk mengatasi kekacauan dari Jakarta hingga Papua.

Nada cerita mencampur action blockbuster, horor supernatural, humor lokal, dan satire kehidupan sehari-hari. Dialog khas: “Bro, ini bukan red flag lagi. Ini udah boss fight!”

## 3. Karakter Playable

| Karakter | Gaya | Skill spesial |
|---|---|---|
| Jaka “Koboi” Satria | Dual-pistol streetwear Jaksel | Jaksel Mode: bullet time + multi-target |
| Citra “Cabe Rawit” Maharani | Precision tactical | Cabe Rawit Barrage |
| Bang Udin | Shotgun dan pertahanan | Jurus Anti-Rusuh: knockback nonletal |
| Nyi Rara | Pemburu supernatural | Peluru Tujuh Penjuru |

## 4. Core Gameplay

### 4.1 Kamera dan Pergerakan

- **Classic Rail:** kamera bergerak otomatis mengikuti spline sinematik.
- **Branching Rail:** pemain memilih cabang jalur.
- **Arena Combat:** berpindah antar-cover saat encounter.
- **Bonus Free Aim:** arena 360 derajat.

Loop: **masuk arena → deteksi ancaman → aim/shoot/cover → combo & rescue → set piece → boss → skor dan upgrade**.

### 4.2 Kontrol

| Aksi | Mouse/Keyboard | Gamepad |
|---|---|---|
| Aim | Mouse | Right stick / gyro |
| Shoot | Left click | RT |
| Reload | Right click | X |
| Cover | Space | LT |
| Special | Q | RB |
| Weapon switch | Scroll | D-pad |
| Dodge | Shift | B |

Tambahan: touchscreen, USB light-gun, Sinden Lightgun, Gun4IR, dan arcade cabinet dengan kalibrasi/adaptor perangkat.

### 4.3 Tembakan, Combo, dan Cover

Hit zones: head/critical, body, arm/disarm, leg/stop, weapon/disarm, weak point/boss. Musuh manusia menggunakan efek arcade tanpa gore realistis. Combo: 3 Nice Shot, 5 Sharp Shooter, 10 Bang Jago, 20 Sultan Trigger, 30 Raja Koboi, 50 Nusantara Legend. Cover: mobil, gerobak bakso, kios, pohon, ATM, kontainer, warung; sebagian bisa hancur.

## 5. Campaign: 10 Chapter, 30 Level

| Chapter | Level | Arena | Musuh dan Boss |
|---|---:|---|---|
| **1. Jakarta Chaos** | 1 | Macet Total Sudirman / SCBD / TransJakarta | Preman jalanan, badut lampu merah, drone; **Raja Macet** |
| | 2 | Mall Madness / food court / basement | Manekin hidup, robot cleaning; **Diskonator 99%** |
| | 3 | Minimarket Tengah Malam | Maskot produk, ATM kesurupan, hantu freezer; **Mbak Kasir 404** |
| **2. Betawi Nightmare** | 4 | Pasar Malam Berhantu | Badut, boneka, pocong; **Raja Komidi Putar** |
| | 5 | Kuburan Tua | Pocong, kuntilanak, tuyul; **Pocong Sultan** |
| | 6 | Festival Ondel-Ondel | Ondel-ondel kesurupan, roh topeng; **Ondel-Ondel Titan** |
| **3. Jawa Mistis** | 7 | Pasar Becek | Preman fiktif, lumpur hidup, tikus mutan; **Juragan Becek** |
| | 8 | Sekolah Tengah Malam | Bayangan supernatural, buku hidup; **Kepala Sekolah Gaib** |
| | 9 | Keraton Bayangan | Wayang hidup, roh keris; **Raja Wayang Hitam** |
| **4. Sumatra Supernatural** | 10 | Kampung Begu Ganjang | Begu ganjang, roh hutan; **Begu Ganjang Agung** |
| | 11 | Danau Toba Mistis | Roh air, kabut hidup; **Penjaga Danau Purba** |
| | 12 | Hutan Harimau Gaib | Akar hidup, bayangan harimau; **Datuk Belang** |
| **5. Bali Dark Paradise** | 13 | Pantai Kuta Chaos | Bajak laut gaib, monster pasir; **Raja Ombak** |
| | 14 | Desa Leak | Leak, roh api, topeng mistis; **Ratu Leak** |
| | 15 | Pura Dimensi Lain | Golem batu, entitas dimensi; **Gerbang Seribu Bayangan** |
| **6. Kalimantan Wild** | 16 | Hutan Orangutan | Drone pemburu liar, akar mutan; **Mecha Orangutan** |
| | 17 | Sungai Buaya | Buaya mekanis, monster rawa; **Buaya Besi** |
| | 18 | Kota Tambang Terlarang | Robot tambang, mesin pengebor; **Excavator Titan** |
| **7. Sulawesi Mystery** | 19 | Kota Tua Makassar | Bajak laut bayangan, robot pelabuhan; **Kapten Ombak Hitam** |
| | 20 | Pegunungan Toraja | Patung kayu hidup, kabut; **Penjaga Lembah Kabut** |
| | 21 | Laut Bunaken | Drone laut, monster karang; **Leviathan Karang** |
| **8. Papua Wildlands** | 22 | Hutan Kabut Papua | Robot pemburu, tumbuhan monster; **Raja Akar** |
| | 23 | Pegunungan Es | Golem es, roh badai; **Titan Es Nusantara** |
| | 24 | Pulau Misterius | Robot ekspedisi, fauna fantasi; **Penjaga Pulau Hilang** |
| **9. Nusantara Apocalypse** | 25 | Bandung Cyber Chaos / Braga | Robot dan kendaraan; **Robot Angkot Transform** |
| | 26 | Surabaya Burning Night | Mesin pelabuhan; **Kontainer Colossus** |
| | 27 | Yogyakarta Shadow Realm / Malioboro | Wayang supernatural; **Raja Bayangan Nusantara** |
| **10. Final Showdown** | 28 | Jakarta Underground / MRT | Robot elite; **Security System 9000** |
| | 29 | Gedung PT. Kacau Abadi | Drone, hologram; **Direktur Operasional Kacau** |
| | 30 | The Ultimate Nusantara Glitch | Arena seluruh Indonesia; **CEO Kacau Abadi**, tiga fase |

**Arahan budaya:** gunakan konsultan lokal untuk tempat sakral dan folklor; hindari menyamakan budaya asli dengan kejahatan. Orangutan asli diselamatkan, sedangkan musuhnya robot pemburu dan mecha. Konflik tawuran digambarkan dengan geng fiktif dewasa atau entitas supernatural, bukan kekerasan realistis terhadap pelajar.

## 6. Desain Boss

Setiap boss mempunyai 3–5 fase, weak point, armor yang bisa hancur, serangan sinematik, environmental interaction, dan finisher.

**Ondel-Ondel Titan:** fase 1 Street Rampage (tangan/kaki), fase 2 Mask Break (inti supernatural), fase 3 Festival Chaos (minion dan sonic wave), final Perfect Shot (tiga weak point dalam lima detik).

**CEO Kacau Abadi:** fase manusia ber-exosuit → robot raksasa → entitas pengubah realitas.

## 7. Arsenal dan Upgrade

| Senjata | Kelas | Efek |
|---|---|---|
| Bang Jago | Pistol | Balanced |
| Santuy | Pistol | Fast reload |
| Cabe Rawit | SMG | Rapid fire |
| Ketoprak Blaster | Shotgun | Wide spread |
| Kopi Susu Magnum | Revolver | High damage |
| Seblak Inferno | Flamethrower fantasi | Area damage |
| Sate Lightning | Energy rifle | Chain lightning |
| Keris Plasma | Special | Spirit damage |
| Angkot Launcher | Launcher komedi | Explosion |
| Rendang Cannon | Heavy cannon | High impact |
| Es Cendol Freeze | Cryo | Freeze |
| Sambal Nuklir | Ultimate | Massive AoE |

Upgrade: damage, accuracy, fire rate, reload, magazine, critical chance, elemental effects. Mata uang: **Koin Koboi**.

## 8. Komedi dan Horor

**Komedi lingkungan:** panci bakso terpental saat cover hancur (“Baksonya belum dibayar!”), mesin kasir mengeluarkan struk lima meter, turis tetap selfie saat monster muncul, NPC terus membuat konten saat kekacauan.

**Voice lines:** “Waduh, auto logout!”, “Bentar bro, isi ulang dulu!”, “Ini healing apa suffering?”, “GG, ez... eh, maksudnya alhamdulillah.”

**Horor:** sudden apparition, bayangan bergerak, bisikan spatial audio, cermin ilusi, flashlight malfunction, teleportasi hantu, false boss defeat. Jumpscare bisa berakhir dengan punchline komedi.

## 9. Grafik AAA dan VFX

Target: Three.js WebGPU bila tersedia, fallback WebGL2. PBR, HDR, dynamic shadow, normal map, refleksi, volumetric fog, bloom, depth of field, motion blur, color grading, decals, GPU instancing, animation blending.

Material prioritas: aspal basah, genangan, lumpur, kaca, logam kendaraan, kain pocong, kayu tradisional, vegetasi tropis, air sungai/laut.

| VFX | Teknik |
|---|---|
| Muzzle flash | Emissive + GPU particles |
| Bullet impact | Decal + debris |
| Explosion | GPU particles + distortion |
| Ghost apparition | Dissolve shader |
| Teleport | Vertex distortion |
| Rain | Instanced particles |
| Fire | Flipbook particles |
| Water splash | Particle system |
| Boss destruction | Authored fragment animation |

Destruction: **Tier 1 cosmetic** (botol/kaca/lampu), **Tier 2 gameplay** (cover/gerobak/pintu), **Tier 3 cinematic** (jembatan/bus/patung raksasa) memakai animasi yang sudah disiapkan.

## 10. AI Musuh

Finite State Machine + Behavior Tree/Utility AI + scripted encounter. State: Idle → Detect → Aim → Attack → Reposition/TakeCover → Reload/Retreat → Stunned/Defeated.

Arketipe: Grunt, Rusher, Sniper, Tank, Flanker, Summoner, Teleporter, Flyer, Trickster, Boss. Dynamic difficulty opsional menyesuaikan akurasi, damage, waktu encounter, continue, dan combo; nonaktif untuk leaderboard kompetitif.

## 11. Mode Permainan

1. Story Campaign: 30 level.
2. Arcade Mode: high score dan ranking.
3. Boss Rush: seluruh boss berurutan.
4. Survival: gelombang tanpa batas.
5. Horror Night: atmosfer lebih menyeramkan.
6. Comedy Chaos: senjata dan physics absurd.
7. Local Co-op: dua crosshair dan skor dalam satu layar.
8. Online Co-op: 2–4 pemain dengan rail camera tersinkronisasi.
9. Arcade Cabinet: attract mode, kalibrasi light-gun, credit simulation, operator settings.

## 12. Arsitektur Teknis

| Layer | Teknologi |
|---|---|
| Core dan aturan game | .NET 10 / C# |
| UI | Blazor |
| Windows host | WPF + BlazorWebView |
| Cross-platform host | Photino.Blazor |
| Renderer | Three.js + TypeScript |
| GPU | WebGPU / WebGL2 |
| Physics | Rapier 3D |
| Animasi | Three.js AnimationMixer |
| Asset | glTF/GLB, KTX2 |
| Audio | Web Audio API |
| Multiplayer | ASP.NET Core + SignalR |
| Persistence | SQLite |
| Tools | Blender, Vite, xUnit, Playwright |

**Prinsip performa:** Three.js/TypeScript memegang render loop, input dan state visual frame-by-frame; C# menangani campaign, progression, scoring, inventory, dan mission rules. Kirim event/state terkontrol melalui JS interop, bukan seluruh transform objek setiap frame.

**Batasan:** WPF hanya Windows. Photino dapat digunakan lintas platform, tetapi fitur GPU dan performa bergantung pada WebView dan driver. Target AAA memerlukan shader, asset pipeline, animasi, dan optimasi khusus.

### Struktur proyek

```text
KoboiJaksel/
├── src/
│   ├── KoboiJaksel.Core/
│   ├── KoboiJaksel.Gameplay/
│   ├── KoboiJaksel.Content/
│   ├── KoboiJaksel.Blazor/
│   ├── KoboiJaksel.WPF/
│   ├── KoboiJaksel.Photino/
│   ├── KoboiJaksel.Server/
│   └── KoboiJaksel.Renderer/
│       ├── src/engine/
│       ├── src/scenes/
│       ├── src/camera/
│       ├── src/combat/
│       ├── src/enemies/
│       ├── src/physics/
│       ├── src/effects/
│       ├── src/shaders/
│       ├── src/audio/
│       └── src/input/
├── tests/
├── tools/LevelEditor/
├── tools/EncounterEditor/
├── tools/AssetPipeline/
├── docs/
└── KoboiJaksel.sln
```

## 13. Data-driven Level

```json
{
  "id": "jakarta_sudirman_01",
  "name": "Macet Total Sudirman",
  "chapter": 1,
  "environment": "jakarta_day",
  "railPath": "sudirman_main",
  "difficulty": "normal",
  "encounters": [
    { "time": 5.0, "type": "enemy_wave", "enemies": [
      { "type": "street_thug", "spawn": "car_left" },
      { "type": "clown", "spawn": "sidewalk_right" }
    ] },
    { "time": 18.0, "type": "environment_event", "event": "bus_crash" },
    { "time": 45.0, "type": "boss", "bossId": "raja_macet" }
  ]
}
```

Editor Blazor: rail paths, spawn placement, encounter timeline, camera preview, boss phases, lighting, VFX, audio trigger, destruction events.

## 14. Contoh Rail Camera

```typescript
import * as THREE from "three";

export class RailCamera {
    private path: THREE.CatmullRomCurve3;
    private progress = 0;

    constructor(
        private camera: THREE.PerspectiveCamera,
        points: THREE.Vector3[]
    ) {
        this.path = new THREE.CatmullRomCurve3(points);
    }

    update(deltaTime: number, speed: number) {
        this.progress = Math.min(1, this.progress + deltaTime * speed);
        const position = this.path.getPointAt(this.progress);
        const tangent = this.path.getTangentAt(this.progress);
        this.camera.position.copy(position);
        this.camera.lookAt(position.clone().add(tangent));
    }
}
```

Untuk produksi: arc-length handling, rotation blending, encounter locks, branch transitions, cinematic easing, collision avoidance.

## 15. Audio

Musik: EDM Jakarta + klakson/perkusi, gamelan ambient untuk kuburan, perkusi tradisional Bali, ambience hutan Kalimantan, orchestral electronic untuk final boss. Adaptive music: Exploration → Alert → Combat → Boss → Victory. Spatial audio dan voice acting bahasa Indonesia/slang lokal.

## 16. Progression

XP, Koin Koboi, upgrade, skin, special abilities, collectibles, secret stages. Koleksi: miniatur Monas/angkot/becak, boneka ondel-ondel, gantungan pocong, topeng tradisional, kartu pos wisata.

Ranking D, C, B, A, S, SS, SSS berdasarkan akurasi, combo, waktu, damage, dan NPC rescue.

## 17. Target Performa

| Preset | Resolusi | Target |
|---|---|---|
| Low | 1080p | 60 FPS |
| Medium | 1080p | 60 FPS |
| High | 1440p | 60 FPS |
| Ultra | 4K | 60 FPS |
| Competitive | 1080p | 120 FPS |

**Ini target, bukan benchmark terverifikasi.** Teknik: frustum/occlusion culling, LOD, KTX2, mesh compression, asset streaming, shader precompile, object pooling, baked lighting, dynamic resolution. Rail camera memungkinkan prefetch dan optimasi visibilitas yang lebih agresif.

## 18. Roadmap

| Fase | Estimasi | Hasil |
|---|---|---|
| Technical Prototype | 2–3 bulan | Renderer, host, Blazor UI, rail, shooting, hit detection, AI, VFX dasar |
| Vertical Slice | 4–6 bulan | Sudirman 10–15 menit, 5–7 musuh, mini boss, boss, cover, destruction |
| Production | 12–24 bulan | 30 level, 10 chapter, progression, multiplayer, audio |
| Polish | 3–6 bulan | QA, performance, accessibility, balancing, release |

Total estimasi **21–39 bulan**, bergantung pada ukuran tim, budget, pipeline aset, dan scope AAA.

## 19. MVP yang Direkomendasikan

1. **Macet Total Sudirman:** action dan destruction.
2. **Pasar Malam Berhantu:** horror dan comedy.
3. **Minimarket Tengah Malam:** absurditas supernatural.

Prioritas produksi: (1) gunplay dan hit feedback, (2) set piece unik setiap level, (3) reusable rail-shooter/encounter/boss engine, (4) performa stabil sebelum memperluas konten.

## 20. Positioning

> **Koboi Jaksel:** *A cinematic Indonesian arcade shooter where urban chaos, supernatural horror, and absurd comedy collide.*

Visi: aksi secepat *Time Crisis*, atmosfer horor *The House of the Dead*, dan humor absurd khas Indonesia.
