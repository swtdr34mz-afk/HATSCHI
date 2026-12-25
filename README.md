# HATSCHI

A shakuhachi plugin: the breathy bamboo flute of Japan, in three lengths, with eight Japanese scales and a sneeze on the mod wheel. Everything is calculated while you play, there are no samples inside.

VST3 for Windows, VST3 / AU / Standalone for Mac, VST3 / LV2 / Standalone for Linux.

![The panel](docs/panel.png)

Build it: `git clone --recursive`, then `cmake -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build --config Release`.

## The measured flute

The numbers in `dsp/measured.inc` (how loud each overtone is, soft and loud) were measured by `tools/recorded/table.py` on a concert recording of a shakuhachi. The recording itself is neither in the plugin nor in this repository.

## The fonts

Kaisei Tokumin and Protest Revolution, both SIL Open Font License (`tools/design/fonts`, `res/gui`).
