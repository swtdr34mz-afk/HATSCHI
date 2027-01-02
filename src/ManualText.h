/* the offline manual of HATSCHI */
#pragma once
#include "SwtdHelp.h"

static const swtd::ManLine kManual[] = {
    { 'P', "A shakuhachi, the bamboo flute of Japan, in three lengths. Everything is calculated while you play, by a player whose breath sometimes bursts out. Hence the name.", "" },
    { 'H', "A night piece in 10 seconds", "" },
    { 'R', "STEP 1 SCALE is on", "The white keys play the scale, tone by tone, and middle C is the root. Five white keys further it comes round again. The black keys are silent. Switch SCALE off for all twelve tones." },
    { 'R', "STEP 2 Pick the scale", "Click the middle of the moon for the scale, a tone around it for the root. The pipe gets longer or shorter with the root, as a player would take another flute. BLACK KEYS puts the five tones on the five black keys instead." },
    { 'R', "STEP 3 Bind the notes", "Hold a key and press the next one: a finger opens or closes a hole. SLIDE makes it glide." },
    { 'R', "STEP 4 Hold a note", "The vibrato comes in late and the breath slowly runs out." },
    { 'R', "STEP 5 Sneeze", "Push the mod wheel, or play hard after a rest, or press the red seal: the breath bursts through the tone. The SNEEZE knob sets how often he does it by himself." },
    { 'R', "STEP 6 Breathe", "BREATH under the knobs: click it and choose what blows, aftertouch, mod wheel, breath controller (CC 2), CC 11, or Learn any other. Then it alone decides, from silence to full. AUTO: velocity, with pressure, CC 2 and CC 11 on top." },
    { 'R', "SPLIT Three flutes, one keyboard", "On: SHAKU plays from D4, LONG from A3, BASS below, and a bound line goes from one to the next. With SCALE on the borders move with the root. Click the flute to play one alone." },
    { 'H', "Half holes", "" },
    { 'P', "D F G A C are open holes and sound clear. The tones between them are holes covered by half: softer, with more breath. So the same scale has another colour on another root of the same pipe, with SCALE off you hear it best.", "" },
    { 'H', "MPE keyboards", "" },
    { 'P', "Switch MPE on and set the keyboard's bend range to 48. Your bends stay free, only the note you land on belongs to the scale.", "" },
    { 'H', "Another tuning", "" },
    { 'P', "HATSCHI follows M1CR0 and every other MTS-ESP master.", "" },
    { 0, nullptr, nullptr },   /* the end: without it the manual reads on behind the list */
};
