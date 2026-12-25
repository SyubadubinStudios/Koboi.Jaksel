# Koboi Jaksel

*[Bahasa Indonesia](README.id.md)*

A first-person, on-rails light-gun shooter set in an Indonesia where traffic jams have kings and haunted minimarkets still print receipts. Action, comedy, horror and Nusantara mythology, in 30 levels.

**Made by Ariana Mischa Fadhila and Raihanna Feyza Jasmine of Syubadubin Studios.**

![Main menu](docs/img/menu.jpg)

| | |
|---|---|
| ![Sudirman, boss fight](docs/img/level01.jpg) | ![Haunted night fair](docs/img/level04.jpg) |
| ![Shadow palace](docs/img/level09.jpg) | ![Bunaken sea](docs/img/level21.jpg) |
| ![Story map](docs/img/map.jpg) | ![Results receipt](docs/img/receipt.jpg) |

## What is in the game

- **Story**: 10 chapters, 30 levels, 30 bosses with three phases and a *Perfect Shot* finisher, hidden souvenirs, and a secret route per chapter.
- **Arcade**: score attack, boss rush, endless survival, horror night, comedy chaos, a daily glitch run and 24 challenges with medals.
- **Together**: two players on one screen, or 2 to 4 online with a room code.
- **Cabinet mode**: demo play, coins and credits, continue countdown, name entry, operator screen and light-gun calibration.
- **Progress**: 4 characters, 12 weapons, 7 upgrade tracks, weapon finishes, an album of everything you have met.
- **Level workshop**: build a level in the game, play it at once, export it as JSON.
- Indonesian and English throughout.

## Download

| System | Installer |
|---|---|
| Windows 10 (1809 or newer) and 11, x64 | [setup.exe](https://github.com/SyubadubinStudios/Koboi.Jaksel/releases/download/v1.0.0/KoboiJaksel-1.0.0-windows-x64-setup.exe) |
| macOS 14 or newer | [Apple silicon .dmg](https://github.com/SyubadubinStudios/Koboi.Jaksel/releases/download/v1.0.0/KoboiJaksel-1.0.0-macos-arm64.dmg), [Intel .dmg](https://github.com/SyubadubinStudios/Koboi.Jaksel/releases/download/v1.0.0/KoboiJaksel-1.0.0-macos-x64.dmg) |
| Ubuntu 24.04, Debian 13 and newer | [x64 .deb](https://github.com/SyubadubinStudios/Koboi.Jaksel/releases/download/v1.0.0/koboi-jaksel_1.0.0_amd64.deb), [arm64 .deb](https://github.com/SyubadubinStudios/Koboi.Jaksel/releases/download/v1.0.0/koboi-jaksel_1.0.0_arm64.deb) |
| Other Linux with `libwebkit2gtk-4.1` | [x64 .tar.gz](https://github.com/SyubadubinStudios/Koboi.Jaksel/releases/download/v1.0.0/KoboiJaksel-1.0.0-linux-x64.tar.gz), [arm64 .tar.gz](https://github.com/SyubadubinStudios/Koboi.Jaksel/releases/download/v1.0.0/KoboiJaksel-1.0.0-linux-arm64.tar.gz) |

The macOS versions have only been tested as far as the menu, not on a real Mac. [Progress.md](Progress.md) lists what has been tested where.

All versions and checksums are on the [releases page](https://github.com/SyubadubinStudios/Koboi.Jaksel/releases). The game installs without administrator rights on Windows, and removing it keeps your save.

The installers are not signed with a paid certificate, so the system warns you the first time:

- **Windows**: choose *More info*, then *Run anyway*.
- **macOS**: drag the game to Applications and open it once. Then go to *System Settings*, *Privacy & Security* and choose *Open Anyway*.
- **Linux**: `sudo apt install ./koboi-jaksel_1.0.0_amd64.deb`, then start *Koboi Jaksel* from the menu. The `.tar.gz` needs no installation: unpack it and run `koboi-jaksel/KoboiJaksel.Desktop`.

## Run it from source

You need the [.NET 10 SDK](https://dotnet.microsoft.com/download) and [Node.js 22.12 or newer](https://nodejs.org). The first build installs the renderer's npm packages by itself.

```bash
# Browser version plus the online server, at http://localhost:5080
dotnet run --project src/KoboiJaksel.Server

# Desktop, Windows, macOS and Linux
dotnet run --project src/KoboiJaksel.Photino

# Desktop, Windows only
dotnet run --project src/KoboiJaksel.WPF
```

WebGPU is used when the browser or WebView offers it, WebGL2 otherwise. Linux needs `libwebkit2gtk-4.1`; Windows needs the WebView2 runtime, which Windows 11 includes.

## Controls

| | Mouse and keyboard | Gamepad |
|---|---|---|
| Aim, shoot | Mouse, left click | Right stick, RT |
| Reload | Right click or R | X |
| Take cover | Space | LT |
| Dodge | Shift | B |
| Special move | Q | RB |
| Switch weapon | Scroll or 1 2 3 | D-pad |
| Pause | Esc | Start |

Sinden and Gun4IR light guns work as a mouse. Calibrate them under Settings.

## Documentation

| | English | Bahasa Indonesia |
|---|---|---|
| How to play | [player-guide.md](docs/en/player-guide.md) | [panduan-pemain.md](docs/id/panduan-pemain.md) |
| Development and architecture | [development.md](docs/en/development.md) | [pengembangan.md](docs/id/pengembangan.md) |
| Level format and workshop | [level-format.md](docs/en/level-format.md) | [format-level.md](docs/id/format-level.md) |
| Running a server | [server.md](docs/en/server.md) | [server.md](docs/id/server.md) |
| Models, images and sound | [assets.md](docs/en/assets.md) | [aset.md](docs/id/aset.md) |
| Cultural review | [culture-review.md](docs/en/culture-review.md) | [tinjauan-budaya.md](docs/id/tinjauan-budaya.md) |

Roadmap: [PLAN.md](PLAN.md). Current state and what has been tested: [Progress.md](Progress.md). Original design: [solution-design.md](solution-design.md).

Licensed under the [MIT licence](LICENSE). Third-party licences: [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).
