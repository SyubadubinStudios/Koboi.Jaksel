# Menjalankan server

*[English](../en/server.md)*

Server menyajikan versi web, papan skor online, dan ruangan co-op. Satu proses, satu berkas SQLite.

```bash
dotnet publish src/KoboiJaksel.Server -c Release -o publish/server
cd publish/server
dotnet KoboiJaksel.Server.dll --urls http://0.0.0.0:5080 --Database /var/lib/koboi/server.db
```

| Pengaturan | Bawaan | Arti |
|---|---|---|
| `Database` | `data/server.db` di samping aplikasi | Database skor |
| `--urls` atau `ASPNETCORE_URLS` | dari launch profile | Alamat yang didengarkan |

Pemain versi desktop mengisi alamat server di *Pengaturan*, bagian *Online*. Versi web memakai server tempat asalnya.

**Pakai HTTPS di internet.** Browser hanya menyediakan WebGPU di `https://` atau `localhost`; tanpa itu pemain mendapat versi WebGL2. Pasang reverse proxy yang mendukung WebSocket di depannya. Ruangan disimpan di memori, jadi jalankan satu instance saja.

## Antarmuka

| | |
|---|---|
| `GET /api/health` | `"ok"` |
| `GET /api/scores/{board}?count=20` | Skor terbaik, dari yang tertinggi |
| `POST /api/scores` | Kirim skor; 20 per menit per alamat |
| `/hub/coop` | Hub SignalR untuk lobi dan pertandingan |

## Batasan yang perlu diketahui

- **Skor dikirim oleh mesin pemain sendiri.** Server menolak nilai yang mustahil, tapi tidak bisa membuktikan permainannya sungguh terjadi. Jangan kaitkan hadiah dengan papan skor sebelum ada pemeriksaan rekaman.
- Tidak ada akun. Nama berupa teks bebas yang dibersihkan dan dipotong menjadi 16 karakter.
- Pertandingan berjalan di mesin tuan rumah. Kalau ia keluar, pertandingan berakhir untuk semua.
- Di belakang proxy, pembatas kiriman hanya melihat alamat proxy, kecuali forwarded headers diatur.
