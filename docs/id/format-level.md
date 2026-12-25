# Format level dan bengkel

*[English](../en/level-format.md)*

![Bengkel level](../img/workshop.jpg)

## Bengkel

Buka *Bengkel level* dari menu, salin salah satu level, lalu ubah. Garis waktu menampilkan kejadian menurut detik di rel. Denah menampilkan titik kemunculan di depan pemain: pilih isinya di kanan, lalu klik sebuah titik. *Coba main* langsung menjalankan level; masalah yang ditemukan muncul di kiri dan harus dibereskan dulu. *Ekspor* menyimpan berkas JSON yang bisa diimpor siapa saja.

## Berkasnya

Level bawaan ada di `src/KoboiJaksel.Content/Data/levels`, satu berkas per level.

```json
{
  "id": "jakarta_sudirman_01",
  "number": 1,
  "name": { "id": "Macet Total Sudirman", "en": "Sudirman Standstill" },
  "chapter": 1,
  "environment": "jakarta_sudirman_01",
  "railPath": "jakarta_sudirman_01",
  "music": "jakarta",
  "horror": 0,
  "encounters": [
    { "time": 4.4, "type": "enemy_wave", "maxActive": 2,
      "enemies": [
        { "type": "street_thug", "spawn": "car_left" },
        { "type": "clown", "spawn": "sidewalk_right", "delay": 3.4 } ] },
    { "time": 15.56, "type": "environment_event", "event": "bus_crash" },
    { "time": 62, "type": "boss", "bossId": "raja_macet" }
  ]
}
```

`time` adalah posisi di rel dalam detik, jadi kamera yang menunggu gelombang selesai tidak menggeser kejadian berikutnya. Kejadian ditulis berurutan menurut waktu. `horror` bernilai 0 sampai 1 dan mengatur rasa takut.

| `type` | Perlu | Fungsi |
|---|---|---|
| `enemy_wave` | `enemies`, boleh ditambah `maxActive` | Kamera menunggu sampai gelombang habis |
| `environment_event` | `event` | Bencana besar yang harus dihindari atau ditahan |
| `boss` | `bossId` | Mengakhiri level; paling banyak satu |
| `duel` | `enemy` | Adu cepat: tembak hanya setelah aba-aba |
| `scare` | `event` | Kejutan di level horor |
| `bonus` | `pickups`, `props`, `duration` | Jeda singkat dengan benda untuk ditembak |
| `branch` | dua `options` atau lebih, masing-masing dengan `rail` | Pemain menembak rambu untuk memilih jalan |
| `dialogue` | `line` | Satu kalimat dialog |

Gelombang, bonus, kejutan, dan boss juga boleh berisi `props`, `civilians`, dan `pickups`.

- **Kejadian besar**: `bus_crash`, `statue_fall`, `ferris_wheel`, `container_drop`, `blackout`, `train_pass`, `wave_surge`, `quake`, `lightning`, `glitch`
- **Kejutan**: `apparition`, `mirror`, `whisper`, `false_end`
- **Benda**: `gas_melon` (meledak), `crate`, `glass`, `gerobak_bakso`, `atm`, `telolet_bus`
- **Warga**: `tourist`, `creator`, `vendor`, `orangutan`
- **Barang pungutan**: `coffee`, `coin`, `ice_tea`

Titik kemunculan ada di `Data/spawns.json`, rel di `Data/rails`, lingkungan di `Data/environments`. Semua id memakai snake_case. `LevelValidator` memeriksa semuanya, baik di bengkel maupun di tes.
