# Progress

Terakhir diperbarui / last updated: 2026-12-25. Rencana berikutnya / what comes next: [PLAN.md](PLAN.md).

## Status

| Bagian / Area | Status | Catatan / Notes |
|---|---|---|
| Simulasi, tembakan, combo, boss 3 fase / Simulation, gunplay, combo, three-phase bosses | Selesai / Done | |
| 30 level, 30 boss, 51 musuh, 12 senjata, 4 karakter / 30 levels, 30 bosses, 51 enemies, 12 weapons, 4 characters | Selesai / Done | Kartun 3D dengan pencahayaan modern, bukan fotorealistis. Karakter, senjata, kendaraan, dan pohon sudah dihaluskan; bangunan masih sederhana / 3D cartoon with modern lighting, not photorealistic. Characters, weapons, vehicles and trees refined; buildings are still simple |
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

| Platform | Diuji / Tested |
|---|---|
| Web, Chrome di / on Windows 11 | Ya, WebGPU dan WebGL2 / Yes, WebGPU and WebGL2 |
| WPF, Windows 11 | Ya, Debug dan Release / Yes, Debug and Release |
| Photino, Windows 11 | Ya, Debug dan Release / Yes, Debug and Release |
| Photino, Linux x64 dan / and macOS arm64 | Hanya dipaketkan, belum dijalankan / Packaged only, never run |
| Firefox, Safari, ponsel asli / real phones | Belum / No. Tata letak ponsel dicek lewat emulasi / Phone layout checked by emulation |
| Gamepad dan light gun asli / real gamepads and light guns | Belum / No |

## Performa / Performance

Target desain (60 dan 120 FPS) **belum diukur secara resmi**. Yang terlihat saat pengembangan di laptop Intel UHD 620, 1280×720, preset medium: sekitar 50 sampai 60 FPS dengan resolusi internal turun otomatis ke 65 sampai 100%. Lewat WebGL2, beberapa detik pertama turun ke 10 sampai 19 FPS selama shader disiapkan.

The design targets (60 and 120 FPS) **have not been formally measured**. Seen during development on an Intel UHD 620 laptop at 1280×720, medium preset: about 50 to 60 FPS, with internal resolution dropping automatically to between 65 and 100%. On WebGL2 the first seconds run at 10 to 19 FPS while shaders are prepared.

## Keterbatasan yang diketahui / Known limits

- Kesulitan diseimbangkan dengan bot, belum dengan manusia. / Difficulty is balanced with a bot, not with people.
- Skor online dikirim oleh mesin pemain, jadi bisa dipalsukan. / Online scores come from the player's machine and can be forged.
- Pertandingan online berakhir bila tuan rumah keluar. / An online match ends when its host leaves.
- Installer belum ditandatangani, jadi Windows dan macOS memberi peringatan. / Installers are not signed, so Windows and macOS show a warning.
- Belum ada server publik; skor online dan co-op perlu server sendiri. / There is no public server; online scores and co-op need your own.
