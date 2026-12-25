# Level format and workshop

*[Bahasa Indonesia](../id/format-level.md)*

![Level workshop](../img/workshop.jpg)

## Workshop

Open *Level workshop* from the menu, copy any level, and change it. The timeline shows encounters by second on the rail. The plan shows the spawn points in front of the player: choose what to place on the right, then click a point. *Play test* starts the level at once; problems are listed on the left and block it until they are fixed. *Export* saves a JSON file that anyone can import.

## The file

Built-in levels live in `src/KoboiJaksel.Content/Data/levels`, one file per level.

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

`time` is the position on the rail in seconds, so the camera waiting for a wave does not shift later encounters. Encounters are in time order. `horror` runs from 0 to 1 and scales fear.

| `type` | Needs | Does |
|---|---|---|
| `enemy_wave` | `enemies`, optional `maxActive` | The camera waits until the wave is cleared |
| `environment_event` | `event` | A large set piece to dodge or take cover from |
| `boss` | `bossId` | Ends the level; at most one |
| `duel` | `enemy` | Quick draw: shoot only after the signal |
| `scare` | `event` | A fright in a horror level |
| `bonus` | `pickups`, `props`, `duration` | A short breather with things to shoot |
| `branch` | two or more `options` with a `rail` | The player shoots a sign to choose a road |
| `dialogue` | `line` | A line of dialogue |

Waves, bonuses, scares and bosses can also hold `props`, `civilians` and `pickups`.

- **Events**: `bus_crash`, `statue_fall`, `ferris_wheel`, `container_drop`, `blackout`, `train_pass`, `wave_surge`, `quake`, `lightning`, `glitch`
- **Scares**: `apparition`, `mirror`, `whisper`, `false_end`
- **Props**: `gas_melon` (explodes), `crate`, `glass`, `gerobak_bakso`, `atm`, `telolet_bus`
- **Civilians**: `tourist`, `creator`, `vendor`, `orangutan`
- **Pickups**: `coffee`, `coin`, `ice_tea`

Spawn points are in `Data/spawns.json`, rails in `Data/rails`, surroundings in `Data/environments`. All ids are snake_case. `LevelValidator` checks all of this in the workshop and in the tests.
