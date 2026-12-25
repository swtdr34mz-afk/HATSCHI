# HANDOFF - PETER MAIER (baritone pan flute, all calculated)

## State (25.12.2026)
- Sound (listening example 1) and look (draft 1) approved. The plugin is built: all tests green on Linux, Windows test version 1 comes from the branch's own build.
- New and not heard by the owner yet: GLISS, the seven scales, the three signature sounds (CONDOR AT DAWN, ALTIPLANO, PEDESTRIAN ZONE).
- This lies on the branch `peter-maier` of the HATSCHI repo, with a history of its own, until the repo PETER-MAIER exists. No PR here (automerge would put it into HATSCHI).

## Next steps
1. The owner plays the test version, wishes go in.
2. The empty public repo PETER-MAIER (the owner makes it). Push this branch as its `main`, take `peter-maier` out of `.github/workflows/build.yml` (push, TEST, concurrency), delete `peter-maier` and `art/peter-maier` here.
3. Only on his "raus": independent check (skill plugin-pruefer), homepage card, manual, Discord text, release 1.0 (VERSION is 0.0.0, CHANGES.md has [major]).

## Decisions
- INIT = listening example 1 (`DEF` in `src/PluginProcessor.h`), GLISS 0, SCALE on, HUAYNO on E.
- The wood follows a photo the owner likes: smoked brown, straight fibres, burnt clouds, charred mouths. Do not change it.
- Send one listening example at a time, with single and bound notes, and say what is before and after.
- Name given by the owner; the trademark register was not looked at.

## Code
- `dsp/panflute.h` the engine: closed pipes, odd overtones (N. H. Fletcher, 2005); slopes, breath and attack are judgement, not measured. The pipes stand in G major, other keys are a tilted pipe (`meri`). `dsp/scales.h` the scales and which siku fits.
- `src/PluginProcessor`: `go` / `nextPipe` = GLISS (a run over the pipes in between, the engine only gets notes), `hand` = the mouse on the pipes.
- `src/PluginEditor`: Control (silver stands still, the stone turns: colour, light and shine are put together per angle), Siku (pipes, sun disc), Mist (breath).
- Pictures: `tools/design/scene.py` with MODE, all five by pushing `art/...` (workflow art, about 23 minutes), then `tools/design/assets.py DIR res/gui` (also writes `src/Keys.h`). `draft.py` = a picture with values, without the plugin.

## Tests
- `cmake -B build -G Ninja -DPM_TOOLS=ON -DPM_FORMATS=VST3`, target `pm_test`: `xvfb-run -a .../pm_test DIR` (all), `DIR panel` (pictures only), `DIR wav FILE` (listening example without and with GLISS). `paint_bench` for the drawing time.
- `tools/build.sh`, `scales_test.py`, `look.py`: the engine alone.
