/* SPDX-License-Identifier: GPL-3.0-or-later
 * Copyright (C) 2026 swtdr34mz (HATSCHI) */
#pragma once
#include <juce_audio_processors/juce_audio_processors.h>
#include <atomic>
#include "hatschi.h"
#include "scales.h"
#include "SwtdMidiLearn.h"
#include "SwtdBreath.h"
#include "SwtdTuning.h"

namespace htp {
enum Param { INST, EDGE, AIR, BAMBOO, WARM, LIFE, SNEEZE, VIB, RATE, SLIDE, ROOM, SIZE, VOL, MPE, SCALE, BLACK, KIND, ROOT, SPLIT, NOW, NPARAM };
inline bool isSwitch(int p) { return p == MPE || p == SCALE || p == BLACK || p == SPLIT || p == NOW; }
enum { NINSTR = ht::alive::NA };
inline const char *instName(int i) { return ht::alive::NAME[i]; }
inline const char *noteName(int pc) { static const char *const N[12] = { "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B" }; return N[((pc % 12) + 12) % 12]; }
juce::String shownAs(int param, float value);
inline bool ofTheSound(int p) { return p < VOL || p == SPLIT; }        /* the scale and its root belong to the piece, not to the sound */
struct Def { const char *id, *name; float lo, hi, def; const char *unit; };
/* the start values = INIT = the first listening example, the approved sound (25.12.2026) */
inline const Def DEF[NPARAM] = {
    { "inst", "FLUTE", 0, NINSTR - 1, ht::alive::SHAKU, "" }, { "edge", "EDGE", 0, 1, .55f, "" }, { "air", "AIR", 0, 1, .50f, "" }, { "bamboo", "BAMBOO", 0, 1, .42f, "" }, { "warm", "WARM", 0, 1, .35f, "" },
    { "life", "LIFE", 0, 1, .55f, "" }, { "sneeze", "SNEEZE", 0, 1, .50f, "" }, { "vib", "VIBRATO", 0, 1, .62f, "" }, { "rate", "RATE", 2.5f, 7, 4.2f, "Hz" }, { "slide", "SLIDE", 0, 1, 0, "" },
    { "room", "ROOM", 0, 1, .30f, "" }, { "size", "SIZE", 0, 1, .62f, "" }, { "vol", "VOLUME", -30, 12, 0, "dB" }, { "mpe", "MPE", 0, 1, 1, "" },
    { "scale", "SCALE", 0, 1, 1, "" }, { "black", "BLACK KEYS", 0, 1, 0, "" }, { "kind", "SCALE KIND", 0, scales::NSCALES - 1, 0, "" }, { "root", "ROOT", 0, 11, 2, "" }, { "split", "SPLIT", 0, 1, 1, "" }, { "now", "HAKUSHON", 0, 1, 0, "" } };
/* SPLIT: every tone goes to the highest flute that can really play it: SHAKU from D4, LONG from A3, BASS below (with another ROOT the pipes are longer or shorter by as much) */
inline int fluteFor(int key, int pipe) { for (int i = 0; i < NINSTR; i++) if (key - pipe >= ht::alive::BOTTOM[i]) return i; return NINSTR - 1; }
struct Set { int p; float v; };
struct Preset { const char *name; std::vector<Set> set; };
inline const std::vector<Preset> &presets()
{
    static const std::vector<Preset> p {
        { "INIT", { { SCALE, 1 } } },
        /* a line in the night: the breath nearly louder than the tone, a wide room, wide slow vibrato */
        { "MOON OVER FUJI", { { INST, ht::alive::SHAKU }, { EDGE, .46f }, { AIR, .64f }, { BAMBOO, .50f }, { WARM, .46f }, { LIFE, .62f }, { SNEEZE, .36f }, { VIB, .74f }, { RATE, 3.7f }, { SLIDE, .12f }, { ROOM, .46f }, { SIZE, .74f }, { SPLIT, 0 } } },
        /* the long one, for held tones: soft, round, close to a hum */
        { "SNOW ON CEDAR", { { INST, ht::alive::LONG_SHAKU }, { EDGE, .30f }, { AIR, .56f }, { BAMBOO, .34f }, { WARM, .66f }, { LIFE, .38f }, { SNEEZE, .10f }, { VIB, .44f }, { RATE, 3.9f }, { SLIDE, .22f }, { ROOM, .50f }, { SIZE, .72f }, { SPLIT, 0 } } },
        /* the bass, dry and near, the breath tears */
        { "HAY FEVER", { { INST, ht::alive::BASS_SHAKU }, { EDGE, .80f }, { AIR, .60f }, { BAMBOO, .74f }, { WARM, .28f }, { LIFE, .82f }, { SNEEZE, .92f }, { VIB, .40f }, { RATE, 4.8f }, { SLIDE, .05f }, { ROOM, .16f }, { SIZE, .45f }, { SPLIT, 0 } } } };
    return p;
}
}
class HatschiProcessor : public juce::AudioProcessor, public swtd::MidiLearnHost, private juce::AudioProcessorValueTreeState::Listener
{
public:
    swtd::MidiLearn midiLearn;
    swtd::MidiLearn &getMidiLearn() override { return midiLearn; }
    HatschiProcessor();
    ~HatschiProcessor() override { apvts.removeParameterListener("now", this); }
    void prepareToPlay(double, int) override;
    void releaseResources() override {}
    bool isBusesLayoutSupported(const BusesLayout &) const override;
    void processBlock(juce::AudioBuffer<float> &, juce::MidiBuffer &) override;
    using AudioProcessor::processBlock;
    juce::AudioProcessorEditor *createEditor() override;
    bool hasEditor() const override { return true; }
    const juce::String getName() const override { return "HATSCHI"; }
    bool acceptsMidi() const override { return true; }
    bool producesMidi() const override { return false; }
    bool isMidiEffect() const override { return false; }
    bool supportsMPE() const override { return true; }
    double getTailLengthSeconds() const override { return 8.0; }
    int getNumPrograms() override { return (int)htp::presets().size(); }
    int getCurrentProgram() override { return program; }
    void setCurrentProgram(int) override;
    const juce::String getProgramName(int i) override { return i >= 0 && i < getNumPrograms() ? htp::presets()[(size_t)i].name : ""; }
    void changeProgramName(int, const juce::String &) override {}
    void getStateInformation(juce::MemoryBlock &) override;
    void setStateInformation(const void *, int) override;
    juce::RangedAudioParameter *param(int p) const { return params[p]; }
    float value(int p) const { return raw[p]->load(); }
    uint32_t sounding() const { return tones.load(); }               /* the tones that sound right now, one bit each, C = 0 */
    int fingered() const { return fingers.load(); }                    /* semitones above the flute's lowest tone, -1: nobody plays */
    float burst() const { return burstShown.load(); }                  /* the sneeze, 0 to 1 */
    float breathOf(int i) const { return breathShown[i].load(); }       /* for the picture: how hard each of the three is blown */
    int playing() const { return instShown.load(); }                   /* and which one played last (SPLIT) */
    int beat() const { return blocks.load(); }                         /* counts the blocks: a host that stops asking for sound leaves everything else as it was */
    float trembling() const { return vibShown.load(); }                /* the vibrato, -1 to 1 */
    int sneezed() const { return sneezes.load(); }                     /* counts the sneezes: the petals fly */
    juce::String userName() const { const juce::ScopedLock l(nameLock); return user; }
    void setUserName(const juce::String &n) { const juce::ScopedLock l(nameLock); user = n; }
    double uiScale = 0.0;
    std::atomic<int> program { 0 };
    swtd::Breath blower;      /* what blows: velocity and everything on top, or one chosen controller */
    juce::AudioProcessorValueTreeState apvts;
private:
    static juce::AudioProcessorValueTreeState::ParameterLayout layout();
    void handle(const juce::MidiMessage &);
    void press(int note, float vel, int ch); void lift(int note);
    void play(int note, float vel, int ch); void stop(int note);
    int wanted() const { return value(htp::SPLIT) > .5f ? -1 : juce::roundToInt(value(htp::INST)); }      /* which flute plays; -1: each key its own */
    int fluteOf(int key) const { return instNow < 0 ? htp::fluteFor(key, solo.pipe) : instNow; }
    void hakushon();
    void silence(); void choose(); void controls(); void render(float *, float *, int);
    void tellScale();
    ht::alive::Players solo; swtd::Tuning tuning; int tapKey = -1, tapLeft = 0; std::atomic<bool> asked { false }; std::atomic<float> nowWas { 0 }; void parameterChanged(const juce::String &, float v) override { if (v > .5f && nowWas.exchange(v) <= .5f) asked = true; else nowWas = v; } scales::Tone tone[128] {}; std::atomic<uint32_t> tones { 0 };
    struct Down { int note = 0; float vel = 0; int ch = 1; };
    Down held[32]; int nheld = 0; bool pedal = false, waits[128] {}, isDown[128] {}; int soloNote = -1, instNow = 0;
    float cc2 = 1, cc11 = 1, wheel = 0, press1 = 0, vol = 1, exprNow = 1, ease = 1; int untilControls = 0; bool byHand = false;
    juce::RangedAudioParameter *params[htp::NPARAM] {}; std::atomic<float> *raw[htp::NPARAM] {};
    std::atomic<float> breathShown[3] {}, vibShown { 0 }; std::atomic<int> instShown { 0 }, sneezes { 0 }, blocks { 0 }, fingers { -1 }; std::atomic<float> burstShown { 0 };
    juce::CriticalSection nameLock; juce::String user; std::vector<float> L, R;
    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR(HatschiProcessor)
};
