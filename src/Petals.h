/* SPDX-License-Identifier: GPL-3.0-or-later
 * Copyright (C) 2026 swtdr34mz (HATSCHI) */
/* The petals on the panel. They lie where the wind left them; the player's breath makes them tremble and takes one along now and then, a sneeze blows them all away.
 * Then new ones fall. When nobody plays and all of them lie still, nothing is worked out. */
#pragma once
#include <juce_graphics/juce_graphics.h>
#include <vector>
#include <cmath>

namespace petals {
struct Home { float x, y, turn, size; };
/* where nothing is written and no knob stands */
inline const std::vector<Home> &homes()
{
    static const std::vector<Home> h { { 47, 392, .6f, .23f }, { 291, 407, 2.4f, .20f }, { 455, 98, 5.1f, .19f }, { 888, 100, 1.2f, .20f }, { 1012, 468, 3.9f, .24f }, { 1034, 640, .2f, .25f }, { 1124, 572, 4.4f, .24f }, { 1446, 516, 2.9f, .23f },
        { 1010, 884, 5.6f, .24f }, { 604, 930, 1.7f, .22f }, { 190, 920, 3.3f, .21f }, { 1180, 914, .9f, .25f }, { 1030, 122, 2.1f, .19f }, { 692, 402, 4.9f, .20f }, { 18, 650, 1.4f, .24f }, { 1462, 126, 3.6f, .20f }, { 858, 922, 5.3f, .18f }, { 356, 652, .4f, .17f } };
    return h;
}
constexpr int KINDS = 6, PLACES = 16; constexpr float CELL = 90, MADE = .25f, MOUTH_X = 962, MOUTH_Y = 204;      /* the open end of the pipe: from there the wind comes */
inline float sm(float a, float b, float x) { x = juce::jlimit(0.0f, 1.0f, (x - a) / (b - a)); return x * x * (3 - 2 * x); }
struct Petal {
    enum State { LIES, FLIES, AWAY, FALLS }; State st = LIES; int kind = 0, home = -1;      /* home -1: one from the branch, it does not come back */
    float x = 0, y = 0, z = 0, vx = 0, vy = 0, vz = 0, turn = 0, vturn = 0, tumble = 0, vtumble = 0, size = .22f, t = 0, wait = 0, sway = 0, shake = 0;
    float grow() const { return size / MADE * (1 + z / 260); }
    float seen() const { return st == AWAY ? 0 : st == FALLS ? 1 - sm(190, 300, z) : 1 - .75f * sm(120, 420, z); }
    juce::Rectangle<int> box() const { const float r = CELL * .30f * grow() + 3; return juce::Rectangle<float>(x - r, y - r, 2 * r, 2 * r).getUnion(juce::Rectangle<float>(x - r + .16f * z, y - r + .22f * z, 2 * r + 4, 2 * r + 5)).getSmallestIntegerContainer(); }
};
class Wind
{
public:
    std::vector<Petal> all;
    int blown = 0;                                            /* counts the gusts (tests) */
    Wind() { int i = 0; for (auto &h : homes()) { Petal p; p.home = i; p.kind = i++ % KINDS; p.sway = 1.7f * (float)i; lie(p, h); all.push_back(p); } }
    bool busy() const { for (auto &p : all) if (p.st != Petal::LIES || p.shake > .01f) return true; return false; }
    /* one step; what must be drawn anew goes to `dirty` */
    template <class F> void step(float dt, float breath, float burst, F dirty)
    {
        const bool gust = burst > .30f && before <= .30f; if (gust) { ++blown; pushed = 0; } before = burst; pushed = juce::jmax(pushed, burst);
        if (gust) for (int i = 0; i < 9 && all.size() < homes().size() + 26; i++) { Petal p; p.home = -1; p.kind = dice.nextInt(KINDS); p.x = 1190 + 270 * dice.nextFloat(); p.y = 610 + 290 * dice.nextFloat(); p.z = 14; p.size = .17f + .09f * dice.nextFloat(); p.turn = 6.28f * dice.nextFloat(); p.wait = .25f * dice.nextFloat(); all.push_back(p); lift(all.back(), .8f); }
        for (auto &p : all) {
            const auto old = p.box(); const bool was = p.seen() > 0; bool moved = false; p.t += dt;
            switch (p.st) {
                case Petal::LIES: {
                    const float to = breath > .03f ? breath : 0; p.shake += (to - p.shake) * (1 - std::exp(-dt * (to > p.shake ? 6 : 3))); if (p.shake < .004f) p.shake = 0; else moved = true;
                    const auto &h = homes()[(size_t)p.home]; const float a = p.t * (5.5f + p.sway * .13f) + p.sway, q = p.shake * (std::sin(a) + .6f * std::sin(a * 2.3f + 1)); p.turn = h.turn + .10f * q; p.x = h.x + .9f * q; p.y = h.y - .4f * q; p.tumble = (float)(p.home % 3) - 1 + .55f * q;
                    if (burst > .30f && p.wait <= 0) p.wait = .02f + std::hypot(h.x - MOUTH_X, h.y - MOUTH_Y) / 2200 + .10f * dice.nextFloat();      /* the gust reaches the near ones first */
                    if (p.wait > 0 && (p.wait -= dt) <= 0) { lift(p, juce::jmax(.45f, pushed)); }
                    else if (dice.nextFloat() < dt * .045f * breath * breath) lift(p, .12f);
                    if (p.st != Petal::LIES) p.wait = 0;
                    break; }
                case Petal::FLIES: {
                    moved = true; const float dx = p.x - MOUTH_X, dy = p.y - MOUTH_Y, r = std::hypot(dx, dy) + 60, w = 70 + 120 * breath + 190 * burst; p.vx += (dx / r * w + 60 * std::sin(p.t * 3.1f + p.sway)) * dt * 1.6f; p.vy += (dy / r * w + 60 * std::cos(p.t * 2.7f + p.sway * 1.3f)) * dt * 1.6f; const float drag = std::exp(-dt * .9f); p.vx *= drag; p.vy *= drag;
                    p.vz += (-38 - 1.1f * p.vz + 45 * breath) * dt; p.z += p.vz * dt; if (p.z < 7) { p.z = 7; p.vz = 26 + 30 * dice.nextFloat(); } p.x += p.vx * dt; p.y += p.vy * dt; p.turn += p.vturn * dt; p.tumble += p.vtumble * dt;
                    if (p.x < -70 || p.x > 1570 || p.y < -70 || p.y > 1030 || p.t > 14) { p.st = Petal::AWAY; p.t = 0; p.wait = 1.2f + 4.5f * dice.nextFloat(); }
                    break; }
                case Petal::AWAY: if (p.home >= 0 && p.t > p.wait) { p.st = Petal::FALLS; p.t = 0; p.z = 300; p.wait = 3.6f + 2.6f * dice.nextFloat(); p.vtumble = (dice.nextBool() ? 1.f : -1.f) * (7 + 6 * dice.nextFloat()); p.vturn = 4 * dice.nextFloat() - 2; p.kind = dice.nextInt(KINDS); p.vx = 60 * dice.nextFloat() - 30; } break;
                case Petal::FALLS: {
                    moved = true; const auto &h = homes()[(size_t)p.home]; const float u = juce::jmin(1.0f, p.t / p.wait), left = 1 - u, l2 = left * left * (3 - 2 * left); p.z = 300 * std::pow(left, 1.25f); const float a = p.t * 2.2f + p.sway;
                    p.x = h.x + l2 * (150 + 2 * p.vx) + 34 * left * std::sin(a); p.y = h.y - l2 * 170 + 16 * left * std::cos(a * 1.3f); p.turn = h.turn + p.vturn * left * 1.6f; p.tumble = (float)(p.home % 3) - 1 + p.vtumble * left * (1.4f + left);
                    if (u >= 1) { lie(p, h); }
                    break; }
            }
            if (moved || was != (p.seen() > 0)) { if (was) dirty(old); if (p.seen() > 0) dirty(p.box()); }
        }
        all.erase(std::remove_if(all.begin(), all.end(), [](const Petal &p) { return p.home < 0 && p.st == Petal::AWAY; }), all.end());
    }
private:
    static void lie(Petal &p, const Home &h) { p.st = Petal::LIES; p.x = h.x; p.y = h.y; p.z = 0; p.turn = h.turn; p.tumble = (float)(p.home % 3) - 1; p.size = h.size; p.wait = 0; p.shake = 0; p.t = 0; }
    void lift(Petal &p, float a)
    {
        const float dx = p.x - MOUTH_X, dy = p.y - MOUTH_Y, r = std::hypot(dx, dy) + 1, v = (170 + 420 * a * std::exp(-r / 800)) * (.35f + .65f * a) * (.8f + .4f * dice.nextFloat()), side = .5f * dice.nextFloat() - .25f;
        p.st = Petal::FLIES; p.t = 0; p.shake = 0; p.vx = v * (dx / r - side * dy / r); p.vy = v * (dy / r + side * dx / r); p.vz = 40 + 130 * a * (.5f + dice.nextFloat()); p.vturn = (dice.nextFloat() - .5f) * (4 + 9 * a); p.vtumble = (dice.nextBool() ? 1.f : -1.f) * (6 + 16 * a * dice.nextFloat());
    }
    juce::Random dice { 11 }; float before = 0, pushed = 0;
};
}
