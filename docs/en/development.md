# Development

*[Bahasa Indonesia](../id/pengembangan.md)*

## Commands

Needs the .NET 10 SDK and Node.js 22.12 or newer. Run everything from the repository root unless a folder is given.

| Task | Command |
|---|---|
| Build everything | `dotnet build KoboiJaksel.sln` |
| Build without touching the renderer | `dotnet build KoboiJaksel.sln -p:SkipRenderer=true` |
| Rules, content and storage tests | `dotnet test tests/KoboiJaksel.Tests` |
| Server and co-op hub tests | `dotnet test tests/KoboiJaksel.Server.Tests` |
| One C# test | `dotnet test tests/KoboiJaksel.Tests --filter "FullyQualifiedName~RulesTests"` |
| Simulation tests | `npm test` in `src/KoboiJaksel.Renderer` |
| One simulation test | `npx vitest run tests/combat.test.ts -t "part of the name"` |
| Browser tests | `npm ci`, then `npx playwright test --project game` in `tests/KoboiJaksel.E2E` |
| One browser test | `npx playwright test menus -g "keyboard"` |
| Refresh the screenshots in `docs/img` | `npx playwright test --project docs` |
| Renderer alone, with hot reload | `npm run play` in `src/KoboiJaksel.Renderer`, then open `http://localhost:5199/?level=jakarta_sudirman_01&bot=1` |

Browser tests use the installed Google Chrome and start the server themselves on port 5090.

The harness page (`npm run play`) reads options from the address: `level`, `bot`, `quality`, `webgl`, `at` (seconds along the rail, `-1` for the boss), `only` (one encounter type), `survival`, `speed`, `mut`, `guns`, `preview`.

## Installers

| Platform | Command | Result in `artifacts/installers` |
|---|---|---|
| Windows x64 | `powershell -File packaging/windows/build.ps1 -Version 1.0.0` (needs [Inno Setup 6](https://jrsoftware.org/isdl.php)) | `setup.exe`, the WPF host |
| macOS | `packaging/macos/build.sh arm64 1.0.0` or `x64`, on a Mac | `.dmg`, the Photino host |
| Linux | `packaging/linux/build.sh x64 1.0.0` or `arm64`, on Linux with `dpkg-deb` | `.deb` and `.tar.gz`, the Photino host |

Each folder also has a `smoke` script that installs the package, starts the game and takes a picture.

Two GitHub Actions workflows run this:

- `ci.yml` runs the C# and simulation tests on Windows, Linux and macOS for every push to `main` and every pull request. Browser tests need a GPU and stay local.
- `installers.yml` builds and tries all five packages. Push a tag to publish them as a GitHub Release, or start it by hand to only build:

```bash
git tag v1.0.1 && git push origin v1.0.1
```

Set the same number in `Directory.Build.props` and update `packaging/release-notes.md` first. The packages are not signed with a paid certificate; see [PLAN.md](../../PLAN.md).

## Projects

```
src/
  KoboiJaksel.Core         Shared contracts, rules (combo, rank, score, difficulty, upgrades), profile
  KoboiJaksel.Content      Game data as JSON (levels, bosses, weapons, ...) and its validator
  KoboiJaksel.Gameplay     Run planning, mission set-up, live session, rewards; storage interfaces
  KoboiJaksel.Persistence  SQLite store for desktop and server
  KoboiJaksel.Renderer     TypeScript and Three.js: rendering, simulation, input, audio, co-op stream
  KoboiJaksel.Blazor       Every screen, shared by all hosts; bundles the renderer and the assets
  KoboiJaksel.Web          Blazor WebAssembly host, saves in the browser
  KoboiJaksel.WPF          Windows host
  KoboiJaksel.Photino      Windows, macOS and Linux host
  KoboiJaksel.Server       Online scores, co-op rooms, and the web version
tests/                     xUnit, SignalR integration and Playwright tests
tools/AssetPipeline/       Blender and image scripts
packaging/                 Installer scripts per platform
```

## The one rule: who owns what

**TypeScript owns every frame. C# owns every rule that outlives a frame.**

```
C#  MissionFactory ──── MissionConfig (JSON, once) ───▶ GameSim (TypeScript, once per frame)
C#  GameSession    ◀─── FrameBatch (about 15 per second) ─── events: hit, kill, rescue, phase, ...
C#  HUD, score, combo, rank, coins, saves                    drawing, physics, audio, input
```

- The renderer never knows about coins, saves or languages. It receives a finished `MissionConfig` and reports what happened.
- C# never asks for positions. If a rule needs one, the simulation makes the decision and sends an event.
- `GameSim` has no rendering code, so vitest plays complete levels without a GPU. C# tests write mission files that vitest plays, and vitest writes event logs that C# scores (`tests/fixtures`). A contract that drifts on one side breaks a test on the other.

When you add a field to a contract, change `Core/Contracts/MissionTypes.cs` and `Renderer/src/contracts.ts` together.

## Rendering

`three/webgpu` picks WebGPU and falls back to WebGL2. All shaders are written in TSL so they compile to both; nothing depends on WebGPU alone. Quality presets control shadows, particles, reflections, ambient occlusion (high and ultra) and post effects. A governor lowers the internal resolution when frames take too long and raises it again later.

Physics (Rapier) moves debris, dropped weapons and shell casings. It is decoration: hits are decided by the simulation, so a level plays the same without it.

## Online co-op

The lobby is a C# SignalR client. During a match each renderer opens its own connection with the ticket from the lobby. The host's machine simulates; the others send aim and buttons and draw the snapshots they receive. The server only relays, checks that a guest speaks for their own seat, and never runs the game.

## Decisions that differ from the design document

| Design | Here | Why |
|---|---|---|
| Rust library if needed | None of our own | Rapier already is Rust compiled to WebAssembly, and nothing else was slow enough to need it |
| `tools/LevelEditor`, `tools/EncounterEditor` | One *Level workshop* screen in `KoboiJaksel.Blazor` | It works in every host and can play a level immediately |
| Not specified | `KoboiJaksel.Web` and `KoboiJaksel.Persistence` | Separate the web host and storage from game logic |
| Recorded sound and music | Synthesised at start-up | No files to license or download; recordings can be added, see [assets.md](assets.md) |

Performance numbers in the design document are targets. [Progress.md](../../Progress.md) says what has actually been seen, and on which machine.

## Adding things

- **Weapon, enemy, boss, challenge, dialogue**: edit the JSON in `src/KoboiJaksel.Content/Data`. New models also need a builder in the asset pipeline. `ContentTests` checks every reference.
- **Level**: use the workshop or write JSON, see [level-format.md](level-format.md).
- **Enemy behaviour**: `Renderer/src/enemies`. **Encounter type**: `Renderer/src/combat`, then `LevelValidator` and the workshop.
- **Screen**: a component in `Blazor/Screens`, a value in `View`, a line in `KoboiApp.razor`. Text goes through `T("Indonesia", "English")`.
