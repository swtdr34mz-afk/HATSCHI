/* the tooltips' words */
#pragma once
#include "SwtdHelp.h"

static const swtd::TipText kTips[] = {
    { "THE FLUTE", u8"Click it to play one flute alone: BASS, LONG or SHAKU. With SPLIT on it follows your playing. The holes that glow are the open ones." },
    { "THE MOON", u8"The scale. Click the middle to pick one, click a tone to make it the root. The lamps on the gold ring are the tones you get." },
    { "SCALE", u8"On: the white keys play the scale, tone by tone, middle C is the root. No wrong notes, the black keys are silent. Off: all twelve tones." },
    { "BLACK KEYS", u8"With SCALE on: the scale lies on the five black keys instead, one octave stays one octave, the white keys are silent." },
    { "SPLIT", u8"On: three flutes share the keyboard, SHAKU from D4, LONG from A3, BASS below (with SCALE on this moves with the root). A bound line goes from one to the next. Off: one flute plays every key." },
    { "MPE", u8"Pressure and bend for every finger on its own (bend range 48). Off: channel pressure and a bend of 2." },
    { "EDGE", u8"How sharp the breath meets the edge. Down: soft and round. Up: more overtones, brighter." },
    { "AIR", u8"The breath around the tone." },
    { "BAMBOO", u8"How loud the pipe itself speaks, thick raw bamboo." },
    { "WARM", u8"Dark and round, or open and bright." },
    { "LIFE", u8"How freely he plays. Held tones move, bend, brush a neighbour. Never twice the same." },
    { "SNEEZE", u8"How often and how hard the breath bursts through a held tone by itself (muraiki). 0: never. The mod wheel does it whenever you want." },
    { "HAKUSHON", u8"One sneeze, at once, into the tone you hold. If nobody plays he sneezes alone. Right-click to put it on a MIDI button." },
    { "VIBRATO", u8"How deep the vibrato gets on long notes." },
    { "RATE", u8"How fast the vibrato is." },
    { "SLIDE", u8"0: bound notes change like a finger on a hole, quick and precise. Up: the fingers roll slowly off the holes and the tone glides." },
    { "ROOM", u8"How much of the room you hear." },
    { "SIZE", u8"From a small room to a temple hall." },
    { "VOLUME", u8"What goes out. It is not part of a sound." },
    { "THE DISPLAY", u8"The sound. Click for the list, the arrows step through it." },
    { "SAVE", u8"Type a name, press Enter: the sound is yours and stays through every update." },
    { "BREATH", u8"What blows the flute. AUTO: how hard you play, with aftertouch, CC 2 and CC 11 on top. Or choose one: aftertouch, mod wheel, CC 2, CC 11, or Learn any other. Then it alone shapes tone and loudness, and a CC at zero is silence." },
};
