# HANDOFF - PETER MAIER (baritone pan flute, all calculated)

## State (25.12.2026)
- Only the sound exists: `dsp/panflute.h`, the player of HATSCHI on closed pipes, one per tone, G3 to G6. No panel, no plugin.
- Listening example 1 was sent to the owner (`python3 tools/demo.py OUT.wav` makes it again). No word on it yet.
- This lies on the branch `peter-maier` of the HATSCHI repo, with a history of its own, until the repo PETER-MAIER exists. Then: push it there as `main` and delete the branch here. Never merge it into HATSCHI.

## Open, waiting for the owner
1. Is the sound right (more or less breath, darker, softer)?
2. A reference recording, best solo. Measured numbers only: the recording never goes into the repo and is never sent along with an example.
3. The empty public repo PETER-MAIER (cannot be created from the chat).

## Decisions
- Name: PETER MAIER, given by the owner. A short web search found no plugin and no known pan flute player of that name; the trademark register was not looked at.
- Send one listening example at a time, with single and bound notes, and say what is before and after.

## Next step
Sound approved -> look (the owner's thumbnail or idea first, one draft) -> plugin. Take the skeleton from HATSCHI `main`: workflows, VERSION 0.0.0, CHANGES.md with [major], `common`, processor, editor, tests. `swtd-card.json`, icon and manual belong to the first version.

## Code
- `tools/build.sh` (core for Python, /tmp/panflute.so), `tools/live.py`, `tools/demo.py`, `tools/look.py` (overtones, breath, attack, clicks; run them from `tools/`).
- Overtones: odd ones carry it, even ones 20 to 50 dB lower at the bottom, 10 to 20 dB in the middle, nearly level at the top (N. H. Fletcher, Acoustics of the panpipes, 2005). The slopes, the breath and the attack are judgement, not measured on a recording.
- Bound: the old pipe rings out while the new one speaks, nothing glides (`ring`, `bound`, `takes`). SLIDE does nothing yet; idea: a glissando over the pipes.
- The pipes stand in G major, other keys are a tilted pipe (`meri`): darker, veiled. The breath rings on the odd overtones (`tube`, half a wave back, upside down).
- `sneeze`, growl and overblown cracks of the shakuhachi are off on purpose. `dsp/scales.h` is still HATSCHI's, the scales for this one are not chosen.
- Checked: 0 clicks, tuning within 1.2 cents, bound changes at most 3 dB deep. Nobody has judged it by ear yet.
