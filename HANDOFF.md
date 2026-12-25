# HANDOFF - HATSCHI (shakuhachi: the approved player of WUESTENWIND, coloured by a real shakuhachi, all calculated)

## State (25.12.2026)
- The sound (listening example 1) is approved: do not change it. The eight scales were sent as example 2, no word on them yet.
- The panel exists as a draft picture (docs/panel-draft.jpg), waiting for the owner's word. No plugin yet: next step is the plugin from WUESTENWIND / TRAUERKLOSS with this panel (workflows on main first), then a Windows test version with `test` + `hold`.
- Where the reference recording comes from is not known yet; the README needs the credit.

## Panel
- `tools/design/painted.py` everything drawn (gold on lacquer, moon, crane, the twelve sword guards), `scene.py OUT PERCENT SAMPLES look [x y w h suffix]` the Blender scene, `draft.py IN.exr OUT.png` writing and glow on top. 100 percent at 110 samples: about 10 minutes on 2 cores; whole at 200 percent needs more than 8 GB, take parts (or the art workflow of TRAUERKLOSS).
- Ideas for it alive: the breath moves the petals and a sneeze blows them away; the holes glow by fingering (D F G A C = 0 1 2 3 4 open, half closed ones half); the lamps on the gold ring are the tones of the scale; the guards are lit from below as far as the knob is turned; the red seal is a button that sneezes at once.
- New against the sisters: SNEEZE (how often he sneezes by himself; not in the engine yet), EDGE = `reed`, BAMBOO = `wood`, switch BLACK KEYS.

## Code
- `dsp/hatschi.h` the engine (from dsp/ney.h of WUESTENWIND; note changes untouched), `dsp/measured.inc` its overtones (`tools/recorded/table.py`).
- New: `meri` (half closed holes: more breath), `ebb` (breath runs out), `sneeze` / `sn` (muraiki, also on the wheel), `scoop`, `hush`, vibrato in the level.
- `dsp/scales.h` SCALE: eight Japanese scales of five tones, SNAP, WHITE (scale tone by tone), BLACK (five black keys = five tones); the pipe follows the root (`Players::pipe`). Two keys can give one tone: in the plugin a tone ends only with its last key. Test `tools/scales_test.py`, example `tools/demo_scales.py`.
- `tools/build.sh`, `demo.py OUT.wav`, `clicks.py`, `tuning.py` (5 cents at most), `recorded/cmp.py` (ours against the reference recording).

## Measured on the reference
- Bottom D: the octave stands 5 dB above the ground tone. From C5 up nearly only the ground tone. Fading takes the overtones 10 to 20 dB more than the tone.
- Breath 1 to 4 kHz: 30 to 38 dB under the tone, on half closed holes 22 to 24, in a sneeze 10 to 15. Above 6 kHz ours stays lower on purpose.
- Vibrato 4 Hz, level 4 dB, pitch 8 cents.
