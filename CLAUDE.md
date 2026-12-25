# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

Needs the .NET 10 SDK and Node.js 22.12+. Run from the repository root unless a folder is given. Full table: `docs/en/development.md`.

```bash
dotnet build KoboiJaksel.sln                       # also bundles the renderer; -p:SkipRenderer=true to skip that
dotnet run --project src/KoboiJaksel.Server        # web version + server at http://localhost:5080
dotnet run --project src/KoboiJaksel.WPF           # or src/KoboiJaksel.Photino

dotnet test tests/KoboiJaksel.Tests                # rules, content, gameplay, storage
dotnet test tests/KoboiJaksel.Server.Tests         # API and SignalR hub
dotnet test tests/KoboiJaksel.Tests --filter "FullyQualifiedName~RulesTests"     # one class or test

# in src/KoboiJaksel.Renderer
npm test                                           # simulation without a GPU
npx vitest run tests/combat.test.ts -t "name"      # one test
npm run typecheck
npm run play                                       # renderer alone at :5199/?level=<id>&bot=1&at=-1 (at=-1: boss)

# in tests/KoboiJaksel.E2E (installed Chrome; starts the server itself on :5090)
npx playwright test --project game                 # about 2 minutes, one worker because there is one GPU
npx playwright test menus -g "keyboard"            # one test
npx playwright test --project docs                 # regenerates docs/img
```

Installers: `packaging/<windows|macos|linux>/build.*`, each with a `smoke` script. Pushing a tag `vX.Y.Z` runs `.github/workflows/installers.yml`, which builds, tries and publishes them as a GitHub Release; update `Directory.Build.props`, `packaging/release-notes.md` and the download links in both READMEs first. `ci.yml` runs the C# and vitest suites on three systems; Playwright needs a GPU and stays local.

Warnings are errors, with the recommended analyzers on. Package versions live in `Directory.Packages.props`. A running server locks its DLLs, so stop it before building.

## Architecture

- **The C#/TypeScript boundary is the central rule.** `KoboiJaksel.Renderer` (Three.js + TypeScript) owns everything that changes per frame: simulation, camera, input, audio. C# owns rules that outlive a frame: campaign, scoring, combo, rank, coins, saves. C# sends one `MissionConfig` at the start; the renderer answers with a `FrameBatch` about 15 times a second. Transforms never cross.
- **Contracts exist twice and change together**: `Core/Contracts/MissionTypes.cs` and `Renderer/src/contracts.ts`. `tests/fixtures` ties them: C# tests write missions that vitest plays, vitest writes event logs that C# scores. `UPDATE_FIXTURES=1 npm test` rewrites the logs.
- **Core / Content / Gameplay**: `Core` has contracts, pure rules and the profile, and depends on nothing. `Content` embeds the game data JSON and validates it. `Gameplay` combines them: `RunPlanner` (modes) → `MissionFactory` → `GameSession` (live scoring) → `ProgressService` (rewards), plus the storage interfaces.
- **Hosts are thin.** All screens are in `KoboiJaksel.Blazor`; a host registers a `HostInfo` and the three stores (`IProfileStore`, `ILeaderboard`, `ILevelStore`). Desktop uses SQLite (`KOBOI_DATA` overrides the folder), the web uses localStorage.
- **Blazor to renderer** goes only through `GameBridge.cs` and `wwwroot/bridge.js`. `GameState` is the application state machine; `KoboiApp.razor` picks the screen from `GameState.View`. The HUD listens to `GameState.Frame`, everything else to `Changed`.
- **`GameSim` has no rendering code**; `MissionScene` and `effects/` react to its events. Physics (Rapier) is cosmetic and must not affect outcomes.
- **WebGPU with WebGL2 fallback.** `three` is aliased to `three/webgpu`; shaders are TSL so both backends work. Do not add WebGPU-only effects.
- **Levels are data.** JSON with a `railPath` and time-ordered `encounters`; ids are snake_case. New encounter behaviour needs the format, `LevelValidator` and the workshop screen (`LevelEditor.razor`) to agree. See `docs/en/level-format.md`.
- **Co-op**: the lobby is C# (`CoopClient`), the match stream is TypeScript (`net/CoopLink.ts`), both on `CoopHub`. The host simulates, the server only relays. A player's number is `Seat.Index`; it can change in the lobby, so identify players by `Seat.Id`.
- Dynamic difficulty must stay off for every mode with a leaderboard.
- No Rust project of our own: Rapier is already Rust compiled to WebAssembly.

UI text always goes through `T("Indonesia", "English")` or a `Text` value.

## Scope and priorities

`solution-design.md` is the original design document (Indonesian); sections are cited as §N. All 30 levels exist; `PLAN.md` has what comes next.

- Production priority (§19): gunplay and hit feedback first, then a unique set piece per level, then the reusable rail/encounter/boss engine, then stable performance before adding content.
- The performance figures in §17 (60 FPS baseline, 120 FPS competitive) are targets, not measured benchmarks. Do not present them as results.

## Project requirements

From `KoboiJaksel.txt`:

- Documentation is bilingual, English and Bahasa Indonesia, and the README and docs include screenshots.
- Keep the roadmap in `PLAN.md` and development tracking in `Progress.md`. Update both language versions of a document together (`docs/en`, `docs/id`, the two READMEs).
- Both the documentation and an in-app scrolling credit must state that the game was made by Ariana Mischa Fadhila and Raihanna Feyza Jasmine of Syubadubin Studios.
- Use the `frontend-design` skill (in `.claude/skills/`) for UI/UX work.
- Models come from scripts in `tools/AssetPipeline/blender` (`kjlib.py` primitives, `smooth.py` fuses soft parts), which also run headless; prefer that when the user's open Blender scene has unsaved work.
- Use the Blender MCP for modelling, sculpting, rigging and animation, and the Rodin MCP (GPT Image Flare) for images and 2D art. Both are configured in `.mcp.json`; the Rodin entry is an absolute path to a local executable, so it only works on a machine that has it there.

Content rules from the design document:

- Human enemies use arcade-style hit effects, with no realistic gore (§4.3).
- Do not equate indigenous cultures with evil, and flag sacred places and folklore for review by local consultants. Real orangutans are rescued; the enemies are poacher robots and mecha. Brawl (tawuran) conflicts involve fictional adult gangs or supernatural beings, never realistic violence against students (§5).
- Player-facing dialogue is Indonesian with Jaksel slang; see §2 and §8 for the tone.
