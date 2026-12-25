# HANDOFF - PETER MAIER (baritone pan flute, all calculated)

## State (25.12.2026)
- Sound: listening example 1 approved by the owner ("gut"). `dsp/panflute.h`, the player of HATSCHI on closed pipes, one per tone, G3 to G6.
- Scales: South American, asked for by the owner. Seven in `dsp/scales.h`, tested (`tools/scales_test.py`), not heard yet.
- Look: draft 1 (`docs/panel.png`) sent, waiting for the answer. No plugin yet.
- This lies on the branch `peter-maier` of the HATSCHI repo, with a history of its own, until the repo PETER-MAIER exists. Then: push it there as `main` and delete the branch here. Never merge it into HATSCHI.

## Open, waiting for the owner
1. Is the look right?
2. The empty public repo PETER-MAIER (cannot be created from the chat).
3. Optional: a reference recording. Measured numbers only, the recording never goes into the repo.

## Look
- A siku (two rows of cane, 22 pipes = the 22 tones of G major from G3 to G6, in turn front and back) on Andean cloth, beaten silver, turquoise. One glow colour, turquoise. The pipe that sounds glows and breathes mist.
- The wood follows a photo the owner likes: smoked brown, straight fine fibres, soft burnt clouds, charred mouths. Do not change it.
- `tools/design`: `cloth.py` (weaving thread by thread, motifs), `scene.py` (Blender, `pip install bpy`; 72 samples about 8 minutes), `draft.py` (writing and glow).
- Knobs: EDGE AIR WOOD WARM LIFE GLISS / VIB RATE ROOM SIZE VOLUME. GLISS is not built in the engine yet (a glissando over the pipes, today's dead SLIDE).

## Decisions
- Name: PETER MAIER, given by the owner. A short web search found no plugin and no known pan flute player of that name; the trademark register was not looked at.
- Send one listening example at a time, with single and bound notes, and say what is before and after.

## Next step
Look approved -> GLISS in the engine -> plugin. Take the skeleton from HATSCHI `main`: workflows, VERSION 0.0.0, CHANGES.md with [major], `common`, processor, editor, tests. `swtd-card.json`, icon and manual belong to the first version.

## Code
- `tools/build.sh` (core for Python, /tmp/panflute.so), `tools/live.py`, `tools/demo.py`, `tools/look.py` (overtones, breath, attack, clicks; run them from `tools/`).
- Overtones: odd ones carry it, even ones 20 to 50 dB lower at the bottom, 10 to 20 dB in the middle, nearly level at the top (N. H. Fletcher, Acoustics of the panpipes, 2005). The slopes, the breath and the attack are judgement, not measured on a recording.
- Bound: the old pipe rings out while the new one speaks, nothing glides (`ring`, `bound`, `takes`). SLIDE does nothing yet; idea: a glissando over the pipes.
- The pipes stand in G major, other keys are a tilted pipe (`meri`): darker, veiled. The breath rings on the odd overtones (`tube`, half a wave back, upside down).
- `sneeze`, growl and overblown cracks of the shakuhachi are off on purpose. 
- Checked: 0 clicks, tuning within 1.2 cents, bound changes at most 3 dB deep. 
