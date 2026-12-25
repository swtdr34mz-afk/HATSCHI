/* SPDX-License-Identifier: MPL-2.0
 * SCALE: only tones of a Japanese scale come out of the keyboard. All have five tones, like the holes of the pipe. Semitones from the root.
 * The pipe follows the root: players take a longer or shorter one for another key, so the root always is the tone with all holes closed
 * and the clear and the veiled tones stay where they belong (see `meri` in hatschi.h). */
#pragma once
#include <cmath>
namespace scales
{
enum { OFF, SNAP, WHITE, BLACK };   /* off / every key moves to the nearest tone / the white keys are the scale, tone by tone / the five black keys are the five tones */
struct Scale { const char *name; int st[5]; };
static const Scale SCALES[] = {
    {"MIYAKO",    {0, 1, 5, 7, 8}},     /* miyako-bushi, the in scale: Sakura. Dark */
    {"INSEN",     {0, 1, 5, 7, 10}},    /* its open sister */
    {"IWATO",     {0, 1, 5, 6, 10}},    /* no fifth: restless */
    {"HIRAJOSHI", {0, 2, 3, 7, 8}},     /* the koto's first tuning */
    {"KUMOI",     {0, 2, 3, 7, 9}},
    {"MIN'YO",    {0, 3, 5, 7, 10}},    /* folk song: exactly the five open holes */
    {"RITSU",     {0, 2, 5, 7, 9}},     /* court music, the yo scale: bright */
    {"RYUKYU",    {0, 4, 5, 7, 11}},    /* Okinawa */
};
constexpr int NSCALES = (int)(sizeof(SCALES) / sizeof(SCALES[0]));
struct Tone { bool on; int key; int degree; };
inline int floorDiv(int a, int b) { return (a >= 0 ? a : a - b + 1) / b; }
/* how much longer (-) or shorter (+) than the usual pipe in D, semitones: root 0..11 (C..B) -> -5..+6 */
inline int pipe(int root) { const int d = ((root - 2) % 12 + 12) % 12; return d > 6 ? d - 12 : d; }
inline Tone map(int key, int mode, int scale, int root) {
    if (mode == OFF) return {true, key, -1};
    const Scale &s = SCALES[scale];
    if (mode == SNAP) {
        const int o = floorDiv(key - root, 12), x = key - root - 12 * o; int best = 99, deg = 0, at = 0;
        for (int i = 0; i < 6; ++i) { const int c = i < 5 ? s.st[i] : 12, d = c > x ? c - x : x - c; if (d < best) { best = d; deg = i % 5; at = c; } }
        return {true, root + 12 * o + at, deg}; }
    static const int W[12] = {0, -1, 1, -1, 2, 3, -1, 4, -1, 5, -1, 6}, B[12] = {-1, 0, -1, 1, -1, -1, 2, -1, 3, -1, 4, -1};
    const int oct = floorDiv(key, 12), base = 62 + pipe(root), n = (mode == WHITE ? W : B)[key - 12 * oct]; if (n < 0) return {false, key, -1};
    /* middle C (white) or the black key beside it is the root next to middle D */
    if (mode == BLACK) return {true, base + 12 * (oct - 5) + s.st[n], n};
    const int step = 7 * (oct - 5) + n, o = floorDiv(step, 5); return {true, base + 12 * o + s.st[step - 5 * o], step - 5 * o};
}
}
