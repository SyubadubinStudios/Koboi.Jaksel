# Koboi Jaksel

*[English](README.md)*

Game tembak orang pertama di atas rel kamera (gaya light gun) di Indonesia yang macetnya punya raja dan minimarket angkernya tetap mencetak struk. Aksi, komedi, horor, dan mitologi Nusantara dalam 30 level.

**Dibuat oleh Ariana Mischa Fadhila dan Raihanna Feyza Jasmine dari Syubadubin Studios.**

![Menu utama](docs/img/menu.jpg)

| | |
|---|---|
| ![Sudirman, lawan boss](docs/img/level01.jpg) | ![Pasar malam berhantu](docs/img/level04.jpg) |
| ![Keraton bayangan](docs/img/level09.jpg) | ![Laut Bunaken](docs/img/level21.jpg) |
| ![Peta cerita](docs/img/map.jpg) | ![Struk hasil](docs/img/receipt.jpg) |

## Isi game

- **Cerita**: 10 bab, 30 level, 30 boss dengan tiga fase dan penutup *Perfect Shot*, suvenir tersembunyi, dan rute rahasia di tiap bab.
- **Arcade**: kejar skor, boss rush, bertahan hidup tanpa batas, malam horor, kacau lucu, glitch harian, dan 24 tantangan bermedali.
- **Main bareng**: berdua di satu layar, atau 2 sampai 4 orang online dengan kode ruangan.
- **Mode ding-dong**: demo otomatis, koin dan kredit, hitung mundur lanjut, isi nama, layar operator, dan kalibrasi light gun.
- **Kemajuan**: 4 karakter, 12 senjata, 7 jalur upgrade, warna senjata, dan album semua yang pernah ditemui.
- **Bengkel level**: buat level di dalam game, langsung coba, lalu ekspor sebagai JSON.
- Seluruh game tersedia dalam Bahasa Indonesia dan Inggris.

## Menjalankan

Perlu [.NET 10 SDK](https://dotnet.microsoft.com/download) dan [Node.js 22.12 atau lebih baru](https://nodejs.org). Build pertama memasang paket npm renderer secara otomatis.

```bash
# Versi browser sekaligus server online, di http://localhost:5080
dotnet run --project src/KoboiJaksel.Server

# Desktop, untuk Windows, macOS, dan Linux
dotnet run --project src/KoboiJaksel.Photino

# Desktop, khusus Windows
dotnet run --project src/KoboiJaksel.WPF
```

WebGPU dipakai bila tersedia di browser atau WebView, kalau tidak game memakai WebGL2. Linux memerlukan `libwebkit2gtk-4.1`. Windows memerlukan runtime WebView2, yang sudah termasuk di Windows 11.

## Kontrol

| | Mouse dan keyboard | Gamepad |
|---|---|---|
| Bidik, tembak | Mouse, klik kiri | Stik kanan, RT |
| Isi ulang | Klik kanan atau R | X |
| Berlindung | Spasi | LT |
| Menghindar | Shift | B |
| Jurus | Q | RB |
| Ganti senjata | Scroll atau 1 2 3 | D-pad |
| Jeda | Esc | Start |

Light gun Sinden dan Gun4IR bekerja sebagai mouse. Kalibrasinya ada di Pengaturan.

## Dokumentasi

| | Bahasa Indonesia | English |
|---|---|---|
| Cara bermain | [panduan-pemain.md](docs/id/panduan-pemain.md) | [player-guide.md](docs/en/player-guide.md) |
| Pengembangan dan arsitektur | [pengembangan.md](docs/id/pengembangan.md) | [development.md](docs/en/development.md) |
| Format level dan bengkel | [format-level.md](docs/id/format-level.md) | [level-format.md](docs/en/level-format.md) |
| Menjalankan server | [server.md](docs/id/server.md) | [server.md](docs/en/server.md) |
| Model, gambar, dan suara | [aset.md](docs/id/aset.md) | [assets.md](docs/en/assets.md) |
| Tinjauan budaya | [tinjauan-budaya.md](docs/id/tinjauan-budaya.md) | [culture-review.md](docs/en/culture-review.md) |

Peta jalan: [PLAN.md](PLAN.md). Kondisi terkini dan apa saja yang sudah diuji: [Progress.md](Progress.md). Desain awal: [solution-design.md](solution-design.md). Lisensi pihak ketiga: [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).
