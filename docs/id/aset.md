# Model, gambar, dan suara

*[English](../en/assets.md)*

## Model

Semua model dibangun oleh skrip Python di `tools/AssetPipeline/blender` dan diekspor sebagai GLB. Ubah skripnya, jalankan, dan game langsung memakai berkas barunya. Dibuat dengan Blender 5.2.

```bash
blender --background --factory-startup --python tools/AssetPipeline/blender/build.py -- src/KoboiJaksel.Blazor/wwwroot/assets/models bosses boss_raja_macet
```

Bagiannya salah satu dari `anims`, `enemies`, `bosses`, `weapons`, `kits`, atau `all`; untuk musuh dan boss, daftar nama yang dipisah koma membatasi apa yang dibangun. Senjata dan properti masing-masing berbagi satu berkas dan selalu dibangun utuh. Semua karakter humanoid berbagi satu kerangka dan satu kumpulan animasi, semua makhluk berkaki empat berbagi yang lain, jadi karakter baru tidak perlu animasi baru.

Tiga berkas mengurus bentuknya:

- `kjlib.py` berisi bentuk dasar (tabung, bentuk bubut, loft, kotak bersudut halus, dedaunan), menyimpan ambient occlusion ke warna vertex, dan menulis GLB.
- `smooth.py` menghaluskan karakter. Bagian lunak sewarna yang bertumpuk, misalnya dada dan lengan baju, diubah menjadi satu distance field, dibulatkan di sambungannya, lalu dijadikan mesh lagi. Bobot tulang disalin kembali dan jumlah segitiga diturunkan sesuai batas. Bagian keras seperti zirah tetap bersudut.
- `bodies.py` berisi tubuh yang dipakai bersama: manusia, jubah, robot, golem, dan makhluk berkaki empat.

`preview.py` merender lembar pratinjau dari berkas GLB yang sudah jadi, cara tercepat untuk menemukan model yang rusak.

## Gambar

Gambar utama, sepuluh gambar bab, empat potret, dan ikon dibuat dengan GPT Image Flare lewat Rodin MCP, lalu dipotong dan dikompresi. Prompt-nya ada di `tools/AssetPipeline/images/prompts.json`.

```bash
python tools/AssetPipeline/images/prepare.py src/KoboiJaksel.Blazor/wwwroot/assets/img keyart=C:/art/keyart.png@1920x1080
```

Gambar itu hanya dipakai di menu. Semua yang terlihat saat bermain adalah 3D.

## Suara dan musik

Tidak ada berkas audio. Efek, instrumen, dan dua belas tema adaptif disintesis saat game dibuka (`Renderer/src/audio`). Musiknya terdiri dari empat lapisan yang mengikuti ketegangan.

Karakter berbicara dengan ocehan sintetis. Pembuatan dialog dengan alat ElevenLabs di Rodin MCP sudah dicoba dan selalu gagal, jadi tidak ada rekaman yang disertakan. Untuk memakai rekaman asli, taruh `<kunci>.mp3` di `wwwroot/assets/voice` dengan kunci dari `Data/lines.json`, lalu daftarkan di `index.json`:

```json
["reload", "bakso"]
```
