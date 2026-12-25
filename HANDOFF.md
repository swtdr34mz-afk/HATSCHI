# HANDOFF - HATSCHI (shakuhachi: the approved player of WUESTENWIND, coloured by a real shakuhachi, all calculated)

## State (25.12.2026)
- The plugin is built. Sound (listening example 1) and look are approved. Test version: pull request with `test` + `hold` (Windows only).
- Next: the owner's word on the test version. For the release: take off `test` and `hold`, add `mac`; the note carries [major], so it becomes 1.0. Then homepage card, manual, thumbnail, Discord (the postman). The owner has a thumbnail of his own.
- No word yet on the eight scales (example 2).
- The colour was measured on a concert recording the owner sent. Player and rights unknown: never put the recording here, never claim a free licence.

## Decisions
- INIT = the approved example (`DEF` in `src/PluginProcessor.h`), SNEEZE .50 = the approved player bit for bit; the volume alone is 4.5 dB lower than in the example.
- SCALE on: the scale runs over the white keys tone by tone (middle C = root), black keys silent; BLACK KEYS the other way round. Moving every key to the nearest tone (SNAP) was rejected on 25.12.: two white keys gave the same tone and seemed dead.
- Three signature sounds: MOON OVER FUJI, SNOW ON CEDAR, HAY FEVER. SIZE above .75 rings longer than ten seconds, keep the sounds below.
- The seal (`now`, HAKUSHON) is a parameter, so it can lie on a MIDI button; saved projects never sneeze when they open.

## Code
- `dsp/hatschi.h` the engine (from dsp/ney.h of WUESTENWIND; note changes untouched), `dsp/measured.inc` its overtones, `dsp/scales.h` the scales.
  Own things: `meri` (half-closed holes), `ebb` (breath runs out), `sneeze` / `sn` (muraiki), `sneezeNow`, `often` / `hard` (the SNEEZE knob), `pipe` (follows the root), `semis` (MTS-ESP).
- `src/PluginProcessor` from TRAUERKLOSS. `src/PluginEditor`: Control (knob), Night (flute, moon, 23 lights), Seal, Blossom with `src/Petals.h`.
- Pictures: `tools/design/scene.py` (Blender), all parts by pushing a branch `art/...` (workflow art, about 7 minutes, artifacts), then `tools/design/assets.py DIR res/gui` writes the pictures and `src/Keys.h`. Two pictures, everything dark and everything alight; each light is cut out of the second.

## Tests
- `cmake -B build -G Ninja -DHT_TOOLS=ON -DHT_FORMATS=VST3`, target `ht_test`, `xvfb-run -a .../ht_test DIR` (all) or `DIR panel` (pictures only); `paint_bench` for the drawing time.
- The engine alone: `tools/build.sh`, `clicks.py`, `tuning.py` (4 cents at most), `scales_test.py`, `demo.py OUT.wav`.

## Later
- Other flutes as a collection: toyos, pan flute, bansuri, dizi, bass recorder.
