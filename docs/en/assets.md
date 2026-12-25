# Models, images and sound

*[Bahasa Indonesia](../id/aset.md)*

## Models

Every model is built by Python scripts in `tools/AssetPipeline/blender` and exported as GLB. Change a script, run it, and the game picks up the new file. Built with Blender 5.2.

```bash
blender --background --factory-startup --python tools/AssetPipeline/blender/build.py -- src/KoboiJaksel.Blazor/wwwroot/assets/models bosses boss_raja_macet
```

The part is one of `anims`, `enemies`, `bosses`, `weapons`, `kits` or `all`; for enemies and bosses, a comma-separated list of names after it limits the build. Weapons and scenery each share one file and are always built whole. All humanoids share one skeleton and one set of clips, all four-legged creatures another, so a new character needs no new animation.

Three files do the shaping:

- `kjlib.py` has the primitives (tubes, lathes, lofts, bevelled boxes, leafy foliage), bakes ambient occlusion into the vertex colours and writes the GLB.
- `smooth.py` finishes characters. Overlapping soft parts of the same colour, such as a chest and its sleeves, are turned into one distance field, rounded where they meet, and meshed again. Skin weights are copied back, and the result is reduced to a triangle budget. Hard parts such as armour keep their edges.
- `bodies.py` has the shared bodies: human, robe, robot, golem and four-legged.

`preview.py` renders a contact sheet of finished GLB files, which is the quickest way to spot a broken model.

## Images

The key art, the ten chapter pictures, the four portraits and the icon were generated with GPT Image Flare through the Rodin MCP, then cropped and compressed. The prompts are in `tools/AssetPipeline/images/prompts.json`.

```bash
python tools/AssetPipeline/images/prepare.py src/KoboiJaksel.Blazor/wwwroot/assets/img keyart=C:/art/keyart.png@1920x1080
```

They are used in menus only. Everything seen during play is 3D.

## Sound and music

There are no audio files. Effects, instruments and twelve adaptive themes are synthesised when the game opens (`Renderer/src/audio`). Music has four layers that follow the action.

Characters speak in synthetic gibberish. Generating the lines with the ElevenLabs tool of the Rodin MCP was tried and failed each time, so no recordings are included. To use real recordings, put `<key>.mp3` in `wwwroot/assets/voice`, using the keys from `Data/lines.json`, and list the keys in `index.json`:

```json
["reload", "bakso"]
```
