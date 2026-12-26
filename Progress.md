# Progress

Terakhir diperbarui / last updated: 2026-12-26. Rencana berikutnya / what comes next: [PLAN.md](PLAN.md).

## Status

| Bagian / Area | Status | Catatan / Notes |
|---|---|---|
| Simulasi, tembakan, combo, boss 3 fase / Simulation, gunplay, combo, three-phase bosses | Selesai / Done | |
| 30 level, 30 boss, 51 musuh, 12 senjata, 4 karakter / 30 levels, 30 bosses, 51 enemies, 12 weapons, 4 characters | Selesai / Done | Seluruh 240 model 3D (13 senjata + tangan, 32 item & proyektil, 55 musuh & sipil, 32 boss, 108 kit lingkungan) dibuat ulang dengan geometri halus Catmull-Clark Subsurf & bevel multi-segmen serta tekstur Cycles PBR penuh (Albedo, Normal, ORM, Emissive) di-render lewat TSL WebGPU/WebGL2 / All 240 3D models (13 weapons + hand, 32 items & projectiles, 55 enemies & civilians, 32 bosses, 108 environment kits) rebuilt with smooth Catmull-Clark Subsurf & multi-segment bevel geometry and full baked Cycles PBR textures (Albedo, Normal, ORM, Emissive) rendered via TSL WebGPU/WebGL2 |
| Arcade, tantangan, harian, ding-dong / Arcade, challenges, daily, cabinet | Selesai / Done | |
| Co-op satu layar dan online / Co-op, local and online | Selesai / Done | Online diuji dengan 2 pemain / Online tested with 2 players |
| Bengkel level / Level workshop | Selesai / Done | Memakai rel dan lingkungan yang ada / Reuses existing rails and environments |
| Web, WPF, Photino, server | Selesai / Done | Lihat tabel platform / See the platform table |
| Musik dan efek sintetis / Synthesised music and effects | Selesai / Done | Dialog berupa ocehan. Generator suara dicoba dan gagal / Dialogue is gibberish. The voice generator was tried and failed |
| Dokumentasi dua bahasa / Bilingual documentation | Selesai / Done | |
| Installer Windows, macOS, Linux dan CI / Installers for Windows, macOS and Linux, and CI | Selesai / Done | Belum ditandatangani / Not signed |
| Tinjauan budaya / Cultural review | Belum / Not started | Rilis 1.0.0 terbit tanpa tinjauan ini; perlu selesai sebelum dipromosikan luas / Release 1.0.0 came out without it; needed before wider promotion |

## Pengujian / Testing

| Suite | Hasil / Result |
|---|---|
| `tests/KoboiJaksel.Tests` | 73 lulus / passed |
| `tests/KoboiJaksel.Server.Tests` | 10 lulus / passed |
| `src/KoboiJaksel.Renderer` (vitest) | 95 lulus / passed; semua 30 level dimainkan bot sampai tamat / a bot finishes all 30 levels |
| `tests/KoboiJaksel.E2E` (Chrome) | 11 lulus / passed |

Tiga suite pertama juga lulus di GitHub Actions pada Windows, Ubuntu, dan macOS (Intel). / The first three suites also pass on GitHub Actions on Windows, Ubuntu and macOS (Intel).

| Platform | Diuji / Tested |
|---|---|
| Web, Chrome di / on Windows 11 | Ya, WebGPU dan WebGL2 / Yes, WebGPU and WebGL2 |
| WPF, Windows 11 | Ya, Debug dan Release / Yes, Debug and Release |
| Photino, Windows 11 | Ya, Debug dan Release / Yes, Debug and Release |
| Installer Windows | Ya, dipasang, level 1 dimainkan bot sampai tamat, dan dicopot di Windows 11; juga dicoba di GitHub Actions / Yes, installed, level 1 finished by a bot, and removed on Windows 11; also tried on GitHub Actions |
| Paket / packages `.deb` x64 dan / and arm64 | Ya, dipasang di Ubuntu 24.04 (GitHub Actions); level 1 berjalan dengan render perangkat lunak. Belum di PC Linux sungguhan / Yes, installed on Ubuntu 24.04 (GitHub Actions); level 1 runs with software rendering. Not yet on a real Linux PC |
| macOS Intel | Sebagian. Aplikasi terbuka, tetapi mesin uji GitHub tidak bisa menjalankan WebGL apa pun di WebKit, jadi permainannya belum pernah terlihat / Partly. The app opens, but GitHub's test machine cannot run any WebGL in WebKit, so the game itself has not been seen |
| macOS Apple silicon | Sebagian. Terpasang, grafis menyala, dan menu tampil di mesin virtual macOS 15 (GitHub Actions). Belum ada level yang dimainkan / Partly. Installs, graphics start and the menu shows on a macOS 15 virtual machine (GitHub Actions). No level has been played yet |
| Firefox, Safari, ponsel asli / real phones | Belum / No. Tata letak ponsel dicek lewat emulasi / Phone layout checked by emulation |
| Gamepad dan light gun asli / real gamepads and light guns | Belum / No |

## Performa / Performance

Target desain (60 dan 120 FPS) **belum diukur secara resmi**. Angka di bawah hanya gambaran dari satu laptop (Intel UHD 620, WebGPU, resolusi dinamis dimatikan) selama beberapa detik di dua level.

The design targets (60 and 120 FPS) **have not been formally measured**. The figures below only give an idea from one laptop (Intel UHD 620, WebGPU, dynamic resolution off), over a few seconds in two levels.

| Preset | Resolusi / Resolution | Sudirman | Kuburan / Graveyard |
|---|---|---|---|
| Medium | 1088×612 | 52 FPS | 43 FPS |
| High | 1280×720 | 26 FPS | 40 FPS |

Dalam permainan biasa resolusi internal turun otomatis untuk menjaga kelancaran. Lewat WebGL2, beberapa detik pertama lebih lambat selama shader disiapkan. / In normal play the internal resolution drops automatically to stay smooth. On WebGL2 the first seconds are slower while shaders are prepared.

## Keterbatasan yang diketahui / Known limits

- Kesulitan diseimbangkan dengan bot, belum dengan manusia. / Difficulty is balanced with a bot, not with people.
- Skor online dikirim oleh mesin pemain, jadi bisa dipalsukan. / Online scores come from the player's machine and can be forged.
- Pertandingan online berakhir bila tuan rumah keluar. / An online match ends when its host leaves.
- Installer belum ditandatangani, jadi Windows dan macOS memberi peringatan. / Installers are not signed, so Windows and macOS show a warning.
- Belum ada server publik; skor online dan co-op perlu server sendiri. / There is no public server; online scores and co-op need your own.
