# Pengembangan

*[English](../en/development.md)*

## Perintah

Perlu .NET 10 SDK dan Node.js 22.12 atau lebih baru. Jalankan dari folder utama repositori, kecuali foldernya disebutkan.

| Tugas | Perintah |
|---|---|
| Build semuanya | `dotnet build KoboiJaksel.sln` |
| Build tanpa menyentuh renderer | `dotnet build KoboiJaksel.sln -p:SkipRenderer=true` |
| Tes aturan, konten, dan penyimpanan | `dotnet test tests/KoboiJaksel.Tests` |
| Tes server dan hub co-op | `dotnet test tests/KoboiJaksel.Server.Tests` |
| Satu tes C# | `dotnet test tests/KoboiJaksel.Tests --filter "FullyQualifiedName~RulesTests"` |
| Tes simulasi | `npm test` di `src/KoboiJaksel.Renderer` |
| Satu tes simulasi | `npx vitest run tests/combat.test.ts -t "bagian nama tes"` |
| Tes browser | `npm ci`, lalu `npx playwright test --project game` di `tests/KoboiJaksel.E2E` |
| Satu tes browser | `npx playwright test menus -g "keyboard"` |
| Memperbarui gambar di `docs/img` | `npx playwright test --project docs` |
| Renderer saja, dengan hot reload | `npm run play` di `src/KoboiJaksel.Renderer`, lalu buka `http://localhost:5199/?level=jakarta_sudirman_01&bot=1` |

Tes browser memakai Google Chrome yang terpasang dan menyalakan server sendiri di port 5090.

Halaman harness (`npm run play`) membaca opsi dari alamat: `level`, `bot`, `quality`, `webgl`, `at` (detik di rel, `-1` untuk boss), `only` (satu jenis kejadian), `survival`, `speed`, `mut`, `guns`, `preview`.

## Installer

| Platform | Perintah | Hasil di `artifacts/installers` |
|---|---|---|
| Windows x64 | `powershell -File packaging/windows/build.ps1 -Version 1.0.0` (perlu [Inno Setup 6](https://jrsoftware.org/isdl.php)) | `setup.exe`, host WPF |
| macOS | `packaging/macos/build.sh arm64 1.0.0` atau `x64`, di Mac | `.dmg`, host Photino |
| Linux | `packaging/linux/build.sh x64 1.0.0` atau `arm64`, di Linux dengan `dpkg-deb` | `.deb` dan `.tar.gz`, host Photino |

Tiap folder juga punya skrip `smoke` yang memasang paketnya, menjalankan game, dan mengambil gambar.

Dua workflow GitHub Actions menjalankannya:

- `ci.yml` menjalankan tes C# dan simulasi di Windows, Linux, dan macOS untuk setiap push ke `main` dan setiap pull request. Tes browser perlu GPU, jadi tetap dijalankan di komputer sendiri.
- `installers.yml` membuat dan mencoba kelima paket. Push sebuah tag untuk menerbitkannya sebagai GitHub Release, atau jalankan manual bila hanya ingin membuat paketnya:

```bash
git tag v1.0.1 && git push origin v1.0.1
```

Samakan dulu nomornya di `Directory.Build.props` dan perbarui `packaging/release-notes.md`. Paket belum ditandatangani dengan sertifikat berbayar; lihat [PLAN.md](../../PLAN.md).

## Proyek

```
src/
  KoboiJaksel.Core         Kontrak bersama, aturan (combo, rank, skor, kesulitan, upgrade), profil
  KoboiJaksel.Content      Data game berupa JSON (level, boss, senjata, ...) beserta pemeriksanya
  KoboiJaksel.Gameplay     Rencana permainan, penyiapan misi, sesi, hadiah; antarmuka penyimpanan
  KoboiJaksel.Persistence  Penyimpanan SQLite untuk desktop dan server
  KoboiJaksel.Renderer     TypeScript dan Three.js: gambar, simulasi, input, audio, aliran co-op
  KoboiJaksel.Blazor       Semua layar, dipakai semua host; membawa bundel renderer dan aset
  KoboiJaksel.Web          Host Blazor WebAssembly, menyimpan di browser
  KoboiJaksel.WPF          Host Windows
  KoboiJaksel.Photino      Host Windows, macOS, dan Linux
  KoboiJaksel.Server       Skor online, ruangan co-op, dan versi web
tests/                     Tes xUnit, integrasi SignalR, dan Playwright
tools/AssetPipeline/       Skrip Blender dan gambar
packaging/                 Skrip installer per platform
```

## Satu aturan utama: siapa memegang apa

**TypeScript memegang setiap frame. C# memegang semua aturan yang umurnya lebih panjang dari satu frame.**

```
C#  MissionFactory ──── MissionConfig (JSON, sekali) ──▶ GameSim (TypeScript, sekali per frame)
C#  GameSession    ◀─── FrameBatch (sekitar 15 per detik) ── kejadian: kena, kalah, selamat, fase, ...
C#  HUD, skor, combo, rank, koin, simpanan                    gambar, fisika, audio, input
```

- Renderer tidak tahu soal koin, simpanan, atau bahasa. Ia menerima `MissionConfig` yang sudah jadi, lalu melaporkan apa yang terjadi.
- C# tidak pernah meminta posisi. Kalau sebuah aturan membutuhkannya, simulasi yang memutuskan lalu mengirim kejadian.
- `GameSim` tidak berisi kode gambar, jadi vitest bisa memainkan level utuh tanpa GPU. Tes C# menulis berkas misi yang dimainkan vitest, dan vitest menulis catatan kejadian yang dinilai C# (`tests/fixtures`). Kontrak yang melenceng di satu sisi akan menggagalkan tes di sisi lain.

Saat menambah kolom pada kontrak, ubah `Core/Contracts/MissionTypes.cs` dan `Renderer/src/contracts.ts` bersamaan.

## Rendering

`three/webgpu` memilih WebGPU dan mundur ke WebGL2 bila perlu. Semua shader ditulis dengan TSL sehingga jalan di keduanya; tidak ada efek yang hanya bergantung pada WebGPU. Preset kualitas mengatur bayangan, partikel, pantulan, ambient occlusion (tinggi dan ultra), dan efek akhir. Resolusi internal turun otomatis saat frame terlalu lama, lalu naik lagi.

Fisika (Rapier) menggerakkan puing, senjata yang jatuh, dan selongsong. Sifatnya hiasan: kena atau tidaknya tembakan diputuskan simulasi, jadi level tetap sama tanpa fisika.

## Co-op online

Lobi memakai klien SignalR di C#. Selama pertandingan setiap renderer membuka koneksinya sendiri dengan tiket dari lobi. Mesin tuan rumah menjalankan simulasi; yang lain mengirim bidikan dan tombol, lalu menggambar snapshot yang diterima. Server hanya meneruskan, memastikan tamu hanya bicara untuk kursinya sendiri, dan tidak pernah menjalankan game.

## Keputusan yang berbeda dari dokumen desain

| Desain | Di sini | Alasan |
|---|---|---|
| Pustaka Rust bila perlu | Tidak ada buatan sendiri | Rapier sudah berupa Rust yang dikompilasi ke WebAssembly, dan tidak ada bagian lain yang cukup lambat untuk memerlukannya |
| `tools/LevelEditor`, `tools/EncounterEditor` | Satu layar *Bengkel level* di `KoboiJaksel.Blazor` | Jalan di semua host dan level bisa langsung dimainkan |
| Tidak disebutkan | `KoboiJaksel.Web` dan `KoboiJaksel.Persistence` | Memisahkan host web dan penyimpanan dari logika game |
| Suara dan musik rekaman | Disintesis saat game dibuka | Tidak ada berkas yang perlu dilisensi atau diunduh; rekaman bisa ditambahkan, lihat [aset.md](aset.md) |

Angka performa di dokumen desain adalah target. [Progress.md](../../Progress.md) mencatat apa yang benar-benar terlihat, dan di mesin apa.

## Menambah sesuatu

- **Senjata, musuh, boss, tantangan, dialog**: ubah JSON di `src/KoboiJaksel.Content/Data`. Model baru juga perlu dibuat di pipeline aset. `ContentTests` memeriksa semua rujukan.
- **Level**: pakai bengkel atau tulis JSON, lihat [format-level.md](format-level.md).
- **Perilaku musuh**: `Renderer/src/enemies`. **Jenis kejadian**: `Renderer/src/combat`, lalu `LevelValidator` dan bengkel.
- **Layar**: komponen di `Blazor/Screens`, satu nilai di `View`, satu baris di `KoboiApp.razor`. Teks ditulis lewat `T("Indonesia", "English")`.
