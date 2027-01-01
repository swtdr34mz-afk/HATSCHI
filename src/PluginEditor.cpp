/* SPDX-License-Identifier: GPL-3.0-or-later
 * Copyright (C) 2026 swtdr34mz (HATSCHI) */
#include "PluginEditor.h"
#include "SwtdGesture.h"
#include "WindowSize.h"
#include "UserPresets.h"
#include "TipsText.h"
#include "ManualText.h"
#include "Keys.h"
using namespace ht_ui; using namespace htp; using juce::Colour;

/* the layout is that of tools/design/scene.py and assets.py */
namespace {
const Colour EMBER(0xffff7a35), INK(0xfff0b46e), GOLD(0xffd5c086), NIGHT(0xff070507);      /* one light for everything that shines: a lantern's red; what is written is gold */
constexpr int rowK[12] = { EDGE, AIR, BAMBOO, WARM, LIFE, SNEEZE, VIB, RATE, SLIDE, ROOM, SIZE, VOL };
const juce::Rectangle<int> DISPLAY(1172, 16, 296, 40), PREV(1172, 16, 42, 40), NEXT(1370, 16, 38, 40), SAVE(1406, 16, 60, 40), NAME(1214, 16, 156, 40);
constexpr float RNAME = 120, RGLASS = 98, CELL = 84; constexpr int NTURNS = 24;
using petals::sm;
/* a picture made for the screen's pixels, put exactly on them (while the window is being resized it only stretches) */
void exact(juce::Graphics &g, const juce::Image &im, juce::Point<float> at, float size, float opacity)
{
    const float s = g.getInternalContext().getPhysicalPixelScaleFactor(); g.setOpacity(opacity);
    if (std::abs((float)im.getWidth() - size * s) < 1.0f) g.drawImageTransformed(im, juce::AffineTransform::scale(1.0f / s).translated(at));
    else g.drawImageTransformed(im, juce::AffineTransform::scale(size / (float)im.getWidth()).translated(at));
}
const auto SMOOTH =
#if JUCE_LINUX
    juce::Graphics::lowResamplingQuality;      /* (no graphics card at work there: every pixel is counted) */
#else
    juce::Graphics::mediumResamplingQuality;
#endif
}

Control::Control(Panel &p, int i, int pr) : param(pr), panel(p), index(i), shade(0.94f + 0.10f * (float)((pr * 37 + 11) % 26) / 25.0f) { setMouseCursor(juce::MouseCursor::UpDownResizeCursor); setTitle(DEF[pr].name); }
bool Control::hitTest(int x, int y) { return juce::Point<float>((float)x, (float)y).getDistanceFrom({ SIDE * .5f, SIDE * .5f }) < 74.0f; }
/* Every cap is rendered in its own place, with the light it has there, in 24 steps over 72 degrees: its blossom comes round five times, so that is every place it can have. It turns, the light stands still.
 * The red stone has 37 pictures of its own. Between two pictures one melts into the other. What came from use turns along, each knob has its own. The fire under the guard burns as far as the value goes. */
void Control::make(float v)
{
    drawn = v; const int n = madeFor = panel.knobSize; const auto &S = panel.dark, &B = panel.lit, &T = panel.turns; const auto &P = panel.pointer; if (n < 4 || S.w < 4 || B.w < 4 || T.w < 4 || P.w < 4) return;
    constexpr float HALF = SIDE * .5f; const float KX = KNOB_X[index % 6], KY = KNOB_Y[index / 6], u = (float)SIDE / (float)n, sx = (float)S.w / 1500, sy = (float)S.h / 960, tx = (float)T.w / (12 * CELL), ty = (float)T.h / (NTURNS * CELL), px = (float)P.w / (37 * CELL), py = (float)P.h / CELL;
    const float turn = juce::degreesToRadians(v * 270.0f - 135.0f), cs = std::cos(turn), sn = std::sin(turn), step = std::fmod(v * 270.0f, 72.0f) / 3.0f, way = v * 36; const int t0 = juce::jlimit(0, NTURNS - 1, (int)step), t1 = (t0 + 1) % NTURNS, p0 = juce::jlimit(0, 35, (int)way); const float tf = juce::jlimit(0.0f, 1.0f, step - (float)t0), pf = way - (float)p0;
    const float ra = juce::degreesToRadians(pf * 7.5f), rb = juce::degreesToRadians((pf - 1) * 7.5f), ca = std::cos(ra), sa = std::sin(ra), cb = std::cos(rb), sb = std::sin(rb), ax = AXIS_X[index] - KX, ay = AXIS_Y[index] - KY;
    struct Hair { float x, y, c, s, l, a; } hair[9]; juce::Random r(param * 7919 + 13); for (auto &h : hair) { const float q = 28 * std::sqrt(r.nextFloat()), a = r.nextFloat() * 6.28f, w = r.nextFloat() * 6.28f; h = { q * std::cos(a), q * std::sin(a), std::cos(w), std::sin(w), 4 + 9 * r.nextFloat(), (r.nextInt(3) ? .18f : -.22f) * (.4f + .6f * r.nextFloat()) }; }
    const float w1 = r.nextFloat() * 6.28f, w2 = r.nextFloat() * 6.28f, w3 = r.nextFloat() * 6.28f, age = .08f + .14f * r.nextFloat();
    auto b = pics::blank(n, n);
    auto tap = [](const auto &im, int ch, float x, float y, float *o) { x = juce::jlimit(0.0f, (float)im.w - 1.01f, x); y = juce::jlimit(0.0f, (float)im.h - 1.01f, y); const int i = (int)x, j = (int)y; const float p = x - (float)i, q = y - (float)j; const uint8_t *a = &im.p[(size_t)((j * im.w + i) * ch)], *c = a + im.w * ch; for (int z = 0; z < ch; z++) o[z] = ((float)a[z] * (1 - p) + (float)a[z + ch] * p) * (1 - q) + ((float)c[z] * (1 - p) + (float)c[z + ch] * p) * q; };
    auto stone = [&](float dx, float dy, float *o) {      /* the stone at this place (from the middle of the knob), two pictures of it, each turned the little that is missing */
        dx -= ax; dy -= ay; float a[4], c[4]; auto at = [&](int f, float x, float y, float *z) { tap(P, 4, ((float)f * CELL + juce::jlimit(1.0f, CELL - 1, CELL * .5f + x)) * px - .5f, (CELL * .5f + y) * py - .5f, z); };
        at(p0, dx * ca + dy * sa, dy * ca - dx * sa, a); at(p0 + 1, dx * cb + dy * sb, dy * cb - dx * sb, c); for (int z = 0; z < 4; z++) o[z] = a[z] + (c[z] - a[z]) * pf; };
    {
        const juce::Image::BitmapData bd(b, juce::Image::BitmapData::writeOnly); const float any = sm(0, .02f, v);
        for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) {
            const float dx = ((float)x + .5f) * u - HALF, dy = ((float)y + .5f) * u - HALF, d = std::sqrt(dx * dx + dy * dy); if (d > 81.5f) continue;
            float k[3], q0[3], l[3]; const float X = (KX + dx) * sx - .5f, Y = (KY + dy) * sy - .5f; tap(S, 3, X, Y, q0); tap(B, 3, X, Y, l); for (int z = 0; z < 3; z++) k[z] = q0[z];
            if (d < 40) {
                float a[3], c[3]; const float gx = ((float)index * CELL + CELL * .5f + dx) * tx - .5f, gy = CELL * .5f + dy, cap = 1 - sm(37.5f, 40, d); tap(T, 3, gx, ((float)t0 * CELL + gy) * ty - .5f, a); tap(T, 3, gx, ((float)t1 * CELL + gy) * ty - .5f, c);
                const float qx = (dx - ax) * cs + (dy - ay) * sn, qy = (dy - ay) * cs - (dx - ax) * sn, dirt = .5f + .5f * std::sin(qx * .125f + w1 + 1.7f * std::sin(qy * .093f + w2)) * std::sin(qy * .137f + w3), on = 1 - sm(29, 32, d); float m = 1.03f - age * dirt * dirt * 1.6f, worn = 0; for (auto &h : hair) { const float zx = qx - h.x, zy = qy - h.y, w = zx * h.c + zy * h.s, e = zy * h.c - zx * h.s; if (w > 0 && w < h.l) { const float line = std::exp(-e * e * 9) * (1 - w / h.l); m += h.a * line; worn += std::abs(h.a) * 190 * line; } }
                m = 1 + (shade * m - 1) * on; worn = (worn + 70 * age * dirt * dirt) * on;      /* on black lacquer wear is what shines: hairlines and a thumb's film */
                const float tint[3] = { 1, .93f, .84f }; for (int z = 0; z < 3; z++) k[z] += ((a[z] + (c[z] - a[z]) * tf) * m + worn * tint[z] - k[z]) * cap; }
            /* the fire: from the lower left round to the value */
            const float at = (std::atan2(dx, -dy) * 57.29578f + 135) / 270, soft = .006f + .030f * sm(66, 80, d) + .13f * (1 - sm(22, 40, d)), on = any * sm(-soft, soft, v - at) * sm(-.05f, .004f, at) * (1 - sm(74, 81.5f, d)); float most = 0; for (int z = 0; z < 3; z++) { const float e = juce::jmax(0.0f, l[z] - q0[z]) * on; most = juce::jmax(most, e); k[z] += e; }
            if (d < 34) { float s[4], sh[4]; stone(dx, dy, s); stone(dx - 1.1f, dy - 1.5f, sh); const float over = 1 - s[3] / 255, dk = 1 - .5f * sh[3] / 255; for (int z = 0; z < 3; z++) k[z] = k[z] * dk * over + s[z]; }
            const float A = juce::jmax(1 - sm(73, 75, d), juce::jmin(1.0f, most / 16)); if (A < .004f) continue; const int a8 = juce::roundToInt(255 * A); int o[3]; for (int z = 0; z < 3; z++) o[z] = juce::jlimit(0, a8, juce::roundToInt(k[z] * A)); ((juce::PixelARGB *)bd.getPixelPointer(x, y))->setARGB((uint8_t)a8, (uint8_t)o[0], (uint8_t)o[1], (uint8_t)o[2]); }
    }
    body = pics::finished(b);
}
void Control::paint(juce::Graphics &g)
{
    auto *pr = panel.proc.param(param); const float n = pr->getValue(); if (std::abs(n - drawn) > 1e-5f || madeFor != panel.knobSize) make(n);
    if (body.isValid()) exact(g, body, {}, SIDE, 1);
    if (panel.proc.midiLearn.isLearning(pr->getParameterIndex())) { g.setColour(INK); g.drawEllipse(SIDE * .5f - 76, SIDE * .5f - 76, 152, 152, 2.5f); }
}
void Control::mouseEnter(const juce::MouseEvent &) { panel.show(param); repaint(); }
void Control::mouseExit(const juce::MouseEvent &) { if (!open) panel.show(-1); repaint(); }
void Control::mouseDown(const juce::MouseEvent &e)
{
    auto *p = panel.proc.param(param);
    if (e.mods.isPopupMenu()) { swtd::MidiLearn::showMenuFor(*this, p); return; }
    if (e.mods.isCommandDown()) return;      /* (typing a value: swtd::ValueEntry) */
    start = p->getValue(); open = true; grip.take(p); panel.show(param);
}
void Control::mouseDrag(const juce::MouseEvent &e)
{
    if (!open) return;
    auto *p = panel.proc.param(param); const float v = juce::jlimit(0.0f, 1.0f, start - (float)e.getDistanceFromDragStartY() / (e.mods.isShiftDown() ? 1100.0f : 240.0f));
    if (std::abs(v - p->getValue()) > 1e-6f) p->setValueNotifyingHost(v);
}
void Control::mouseUp(const juce::MouseEvent &) { if (!open) return; open = false; grip.letGo(); if (!isMouseOver()) panel.show(-1); }
void Control::mouseDoubleClick(const juce::MouseEvent &e)
{
    if (e.mods.isPopupMenu()) return;
    auto *p = panel.proc.param(param); swtd::gestureTouch(this, p); p->setValueNotifyingHost(p->getDefaultValue()); start = p->getValue();
}
void Control::mouseWheelMove(const juce::MouseEvent &, const juce::MouseWheelDetails &w)
{
    const int s = swtd::wheelSteps(this, w); if (s == 0) return;
    auto *p = panel.proc.param(param); const float v = juce::jlimit(0.0f, 1.0f, p->getValue() + (float)s * 0.02f); if (std::abs(v - p->getValue()) < 1e-6f) return;
    swtd::gestureTouch(this, p); p->setValueNotifyingHost(v);
}

Bead::Bead(Panel &p, int pr, juce::Rectangle<int> area) : param(pr), panel(p) { setBounds(area); setMouseCursor(juce::MouseCursor::PointingHandCursor); setTitle(shownAs(pr, 1)); }
bool Bead::on() const { return panel.proc.value(param) > .5f; }
void Bead::paint(juce::Graphics &g)
{
    const auto c = juce::Point<float>(15, (float)getHeight() * .5f); if (isMouseOver()) { g.setColour(GOLD.withAlpha(.65f)); g.drawEllipse(c.x - 11.5f, c.y - 11.5f, 23, 23, 1.2f); }
    if (panel.proc.midiLearn.isLearning(panel.proc.param(param)->getParameterIndex())) { g.setColour(INK); g.drawRoundedRectangle(getLocalBounds().toFloat().reduced(2), 6, 2); }
}
void Bead::mouseDown(const juce::MouseEvent &e)
{
    auto *p = panel.proc.param(param); if (e.mods.isPopupMenu()) { swtd::MidiLearn::showMenuFor(*this, p); return; }
    swtd::gestureTouch(this, p); p->setValueNotifyingHost(on() ? 0.0f : 1.0f); panel.say(juce::String(DEF[param].name) + "   " + shownAs(param, panel.proc.value(param)));
}

/* ---- the night. There are two pictures: everything dark, and everything alight. Each light is cut out of the second one and laid over the first, as strong as it shines. */
void Night::fit(const pics::Rgb &a, const pics::Rgb &b)
{
    const float s = (float)a.w / 1500.0f; std::vector<juce::Image> made((size_t)LAMPS);
    pics::each(LAMPS, [&](int l) {
        const bool ring = l < BEADS, bead = l >= BEADS && l < HOLES, hole = l >= HOLES && l < PIPES; const float an = (float)l * juce::MathConstants<float>::twoPi / 12;
        const juce::Point<float> c = ring ? juce::Point<float>(MOON_X + RING_R * std::sin(an), MOON_Y - RING_R * std::cos(an)) : bead ? juce::Point<float>(BEAD_X[l - BEADS], BEAD_Y) : hole ? juce::Point<float>(HOLE_X[l - HOLES], HOLE_Y[l - HOLES]) : juce::Point<float>(PIPE_X[l - PIPES], PIPE_Y[l - PIPES]);
        const auto r = juce::Rectangle<float>(ring ? 108.f : bead ? 104.f : hole ? 124.f : 132.f, ring ? 108.f : bead ? 70.f : hole ? 124.f : 64.f).withCentre(c);
        const auto q = r.transformedBy(juce::AffineTransform::scale(s)).getSmallestIntegerContainer().getIntersection({ 0, 0, a.w, a.h }); auto im = pics::blank(q.getWidth(), q.getHeight()); lamp[l].box = q.toFloat() / s; const juce::Image::BitmapData o(im, juce::Image::BitmapData::writeOnly);
        for (int y = 0; y < q.getHeight(); y++) for (int x = 0; x < q.getWidth(); x++) {
            const size_t i = (size_t)(((y + q.getY()) * a.w + x + q.getX()) * 3); const uint8_t *A = &a.p[i], *B = &b.p[i]; const int most = juce::jmax(B[0] - A[0], B[1] - A[1], B[2] - A[2]); if (most < 3) continue;
            const float X = ((float)(x + q.getX()) + .5f) / s, Y = ((float)(y + q.getY()) + .5f) / s, dx = X - c.x, dy = Y - c.y; float w;
            if (ring) { float turn = std::atan2(X - MOON_X, MOON_Y - Y) / juce::MathConstants<float>::twoPi * 12 - (float)l; turn -= 12 * std::round(turn / 12); w = (1 - sm(.30f, .56f, std::abs(turn))) * (1 - sm(36, 53, std::hypot(dx, dy))); }
            else if (bead) w = 1 - sm(13, 33.5f, std::hypot(dx * .68f, dy)); else if (hole) w = 1 - sm(40, 61, std::hypot(dx, dy)); else w = (1 - sm(48, 65, std::abs(dx))) * (1 - sm(18, 31, std::abs(dy)));
            const float on = sm(2, 22, (float)most) * w; const int A8 = juce::jlimit(0, 255, juce::roundToInt(255 * on)); ((juce::PixelARGB *)o.getPixelPointer(x, y))->setARGB((uint8_t)A8, (uint8_t)juce::jmin(A8, (int)((float)B[0] * on)), (uint8_t)juce::jmin(A8, (int)((float)B[1] * on)), (uint8_t)juce::jmin(A8, (int)((float)B[2] * on))); }
        made[(size_t)l] = im; });
    for (int i = 0; i < LAMPS; i++) lamp[i].light = pics::finished(made[(size_t)i]);
}
void Night::Lamp::draw(juce::Graphics &g, float v) const { if (v >= .004f && light.isValid()) exact(g, light, box.getPosition(), box.getWidth(), juce::jmin(1.0f, v)); }
/* the flute: from the cord to the open end */
int Night::who(juce::Point<int> p)
{
    const float x = (float)p.x, y = (float)p.y; if (x > 962) return -1; const float top = juce::jmap(x, 0.f, 640.f, 166.f, 130.f) - 40 * sm(720, 940, x), low = juce::jmap(x, 0.f, 640.f, 332.f, 304.f) + 14 * sm(720, 940, x); if (y < top || y > low) return -1;
    return x < 334 ? 2 : x < 490 ? 1 : 0;
}
/* the four holes in front, from the open end up: D none, F one, G two, A three, C all of them; what lies between is a hole covered by half */
float Night::open(int semi, int hole) { static const float O[12] = { 0, .45f, .75f, 1, 1.45f, 2, 2.45f, 3, 3.35f, 3.7f, 4, 4 }; return juce::jlimit(0.0f, 1.0f, O[((semi % 12) + 12) % 12] - (float)(3 - hole)); }
Night::Place Night::onDisc(juce::Point<int> p, int *root)
{
    const float x = (float)p.x - MOON_X, y = (float)p.y - MOON_Y, r = std::hypot(x, y); if (r < RGLASS) return GLASS; if (r > 212) return NOWHERE;
    if (root != nullptr) *root = (juce::roundToInt(std::atan2(x, -y) / juce::MathConstants<float>::twoPi * 12) + 12) % 12;
    return RING;
}
void Night::set(int pr, int v) { auto *p = panel.proc.param(pr); const float to = p->convertTo0to1((float)v); if (std::abs(to - p->getValue()) > 1e-6f) { swtd::gestureTouch(this, p); p->setValueNotifyingHost(to); } panel.say(juce::String(DEF[pr].name) + "   " + shownAs(pr, (float)v)); }
void Night::mouseMove(const juce::MouseEvent &e)
{
    int root = 0; const auto at = onDisc(e.getPosition(), &root); const int h = at == NOWHERE ? who(e.getPosition()) : at == GLASS ? 100 : 200 + root; if (h == hover) return;
    hover = h; setMouseCursor(h >= 0 ? juce::MouseCursor::PointingHandCursor : juce::MouseCursor::NormalCursor);
    if (h >= 200) panel.say(juce::String("ROOT   ") + noteName(root), 900); else if (h == 100) panel.say("SCALE   " + shownAs(KIND, panel.proc.value(KIND)), 900); else if (h >= 0) panel.say(instName(h), 900);
}
void Night::mouseExit(const juce::MouseEvent &) { hover = -1; }
void Night::menu()
{
    juce::PopupMenu m; const int now = juce::roundToInt(panel.proc.value(KIND)); for (int i = 0; i < scales::NSCALES; i++) m.addItem(1 + i, scales::SCALES[i].name, true, i == now);
    juce::Component::SafePointer<Night> me(this); m.showMenuAsync(juce::PopupMenu::Options().withTargetComponent(this).withTargetScreenArea(localAreaToGlobal(juce::Rectangle<int>(120, 60).withCentre({ (int)MOON_X, (int)MOON_Y }))), [me](int r) { if (me != nullptr && r > 0) me->set(KIND, r - 1); });
}
void Night::mouseDown(const juce::MouseEvent &e)
{
    int root = 0; const auto at = onDisc(e.getPosition(), &root);
    if (e.mods.isPopupMenu()) { swtd::MidiLearn::showMenuFor(*this, panel.proc.param(at == GLASS ? KIND : at == RING ? ROOT : INST)); return; }
    if (at == GLASS) menu(); else if (at == RING) set(ROOT, root); else if (const int i = who(e.getPosition()); i >= 0) panel.choose(i);
}
void Night::mouseWheelMove(const juce::MouseEvent &e, const juce::MouseWheelDetails &w)
{
    const auto at = onDisc(e.getPosition()); if (at == NOWHERE) return; const int s = swtd::wheelSteps(this, w); if (s == 0) return;
    const int pr = at == GLASS ? KIND : ROOT, n = pr == KIND ? scales::NSCALES : 12; set(pr, ((juce::roundToInt(panel.proc.value(pr)) + (s > 0 ? 1 : -1)) % n + n) % n);
}
void Night::light(int i, float to, float dt, float up, float down)
{
    auto &l = lamp[i]; l.v += (to - l.v) * juce::jmin(1.0f, dt * (to > l.v ? up : down)); if (std::abs(l.v - to) < 0.004f) l.v = to;
    if (std::abs(l.v - l.shown) > 0.008f || (l.v == to && l.shown != to)) { l.shown = l.v; repaint(l.box.getSmallestIntegerContainer().expanded(1)); }
}
void Night::step(float dt)
{
    const bool all = panel.proc.value(SPLIT) > .5f, alive = panel.quiet < .6f; const int plays = all ? panel.proc.playing() : juce::roundToInt(panel.proc.value(INST)), f = alive ? panel.proc.fingered() : -1;
    const auto &sc = scales::SCALES[juce::roundToInt(panel.proc.value(KIND))]; const int root = juce::roundToInt(panel.proc.value(ROOT)); const bool on = panel.proc.value(SCALE) > .5f; const uint32_t now = alive ? panel.proc.sounding() : 0; uint32_t in = 0;
    for (int c : sc.st) in |= 1u << ((root + c) % 12);
    for (int i = 0; i < 12; i++) light(i, (now >> i & 1) ? 1.0f : (in >> i & 1) ? (on ? (i == root ? .74f : .56f) : 0.10f) : 0.0f, dt, 22, 6);
    for (int i = 0; i < 4; i++) light(BEADS + i, panel.beads[i]->on() ? 0.92f : 0.0f, dt, 16, 16);
    float breath = 0; if (alive) for (int i = 0; i < 3; i++) breath = juce::jmax(breath, panel.proc.breathOf(i));
    for (int i = 0; i < 4; i++) light(HOLES + i, f < 0 ? 0.0f : open(f, i) * juce::jmin(1.0f, .45f + .75f * breath), dt, 26, 9);
    for (int i = 0; i < 3; i++) light(PIPES + i, i == plays ? 1.0f : 0.0f, dt, 14, 8);
    const int d = root + 16 * juce::roundToInt(panel.proc.value(KIND)) + (on ? 4096 : 0) + (panel.proc.value(BLACK) > .5f ? 8192 : 0); if (d != seenDisc) { seenDisc = d; repaint(juce::Rectangle<float>(292, 292).withCentre({ MOON_X, MOON_Y }).getSmallestIntegerContainer()); }
}
void Night::paint(juce::Graphics &g)
{
    const auto clip = g.getClipBounds(); g.setImageResamplingQuality(juce::Graphics::mediumResamplingQuality);
    for (auto &l : lamp) if (l.shown > 0.004f && clip.toFloat().intersects(l.box)) l.draw(g, l.shown);
    if (!clip.toFloat().intersects(juce::Rectangle<float>(292, 292).withCentre({ MOON_X, MOON_Y }))) return;
    /* ink on the moon: the tones of the scale black, the others pale, a red brush around the root */
    const auto &sc = scales::SCALES[juce::roundToInt(panel.proc.value(KIND))]; const int root = juce::roundToInt(panel.proc.value(ROOT)); const bool on = panel.proc.value(SCALE) > .5f; uint32_t in = 0; for (int c : sc.st) in |= 1u << ((root + c) % 12);
    const Colour black(0xff1a0b0b), pale(0xff6b4524); for (int i = 0; i < 12; i++) { const float a = (float)i * juce::MathConstants<float>::twoPi / 12; const bool yes = in >> i & 1; g.setColour(yes ? black.withAlpha(on ? .96f : .60f) : pale.withAlpha(on ? .88f : .60f)); panel.write(g, noteName(i), { MOON_X + RNAME * std::sin(a), MOON_Y - RNAME * std::cos(a) }, yes ? 19.5f : 17, .03f); }
    if (on) { const float a = (float)root * juce::MathConstants<float>::twoPi / 12; juce::Path p; p.addCentredArc(MOON_X + RNAME * std::sin(a), MOON_Y - RNAME * std::cos(a), juce::String(noteName(root)).length() > 1 ? 20.5f : 15.5f, 15.8f, .4f, 0, 6.02f, true); g.setColour(Colour(0xffb3201a).withAlpha(.9f)); g.strokePath(p, juce::PathStrokeType(2.2f, juce::PathStrokeType::curved, juce::PathStrokeType::rounded)); }
    const bool black5 = panel.proc.value(BLACK) > .5f; g.setColour(black.withAlpha(on ? .97f : .55f)); panel.write(g, sc.name, { MOON_X, MOON_Y - (on ? 16.f : 10.f) }, 37, .055f, 178); g.setColour(black.withAlpha(on ? .95f : .75f)); panel.write(g, on ? "ON " + juce::String(noteName(root)) : "SCALE OFF", { MOON_X, MOON_Y + (on ? 17.f : 27.f) }, 18, .10f); if (on) panel.write(g, black5 ? "BLACK KEYS" : "WHITE KEYS", { MOON_X, MOON_Y + 41 }, 14, .06f);
}

/* ---- the seal */
Seal::Seal(Panel &p) : panel(p) { setMouseCursor(juce::MouseCursor::PointingHandCursor); setTitle("HAKUSHON"); }
bool Seal::hitTest(int x, int y) { return juce::Rectangle<int>(104, 104).withCentre(getLocalBounds().getCentre()).contains(x, y); }
void Seal::step(float dt) { const float to = juce::jmax(down ? 1.0f : 0.0f, .8f * (panel.quiet < .6f ? panel.proc.burst() : 0.0f)); glow += (to - glow) * juce::jmin(1.0f, dt * (to > glow ? 30 : 7)); if (std::abs(glow - to) < .004f) glow = to; if (std::abs(glow - shown) > .008f || (glow == to && shown != to)) { shown = glow; repaint(); } }
void Seal::paint(juce::Graphics &g)
{
    const auto c = getLocalBounds().toFloat().getCentre(); const auto r = juce::Rectangle<float>(103, 101).withCentre(c.translated(0, .5f));
    if (shown > .004f) {      /* light from inside: it runs out softly around the stone */
        for (int i = 12; i > 0; i--) { g.setColour(Colour(0xffff3a14).withAlpha(.022f * shown * (float)(13 - i) / 4)); g.fillRoundedRectangle(r.expanded((float)i * 1.35f), 9 + (float)i * 1.35f); }
        if (hot.isValid()) exact(g, hot, {}, (float)getWidth(), juce::jmin(1.0f, shown)); }
    if (isMouseOver() && !down) { g.setColour(GOLD.withAlpha(.55f)); g.drawRoundedRectangle(r.expanded(2.5f), 11, 1.4f); }
    if (panel.proc.midiLearn.isLearning(panel.proc.param(NOW)->getParameterIndex())) { g.setColour(INK); g.drawRoundedRectangle(r.expanded(4), 12, 2.5f); }
}
void Seal::mouseDown(const juce::MouseEvent &e)
{
    auto *p = panel.proc.param(NOW); if (e.mods.isPopupMenu()) { swtd::MidiLearn::showMenuFor(*this, p); return; }
    down = true; grip.take(p); p->setValueNotifyingHost(1); panel.say("HAKUSHON!", 900);
}
void Seal::mouseUp(const juce::MouseEvent &) { if (!down) return; down = false; panel.proc.param(NOW)->setValueNotifyingHost(0); grip.letGo(); }

/* the stone itself, alight from inside: red and gold both brighter, so that the writing stays clear */
void Seal::fit(const pics::Rgb &a)
{
    const float s = (float)a.w / 1500.0f; const int n = juce::roundToInt((float)getWidth() * s), x0 = juce::roundToInt((float)getX() * s), y0 = juce::roundToInt((float)getY() * s); auto im = pics::blank(n, n);
    { const juce::Image::BitmapData o(im, juce::Image::BitmapData::writeOnly); for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) {
        const int X = x + x0, Y = y + y0; if (X >= a.w || Y >= a.h) continue; const uint8_t *q = &a.p[(size_t)((Y * a.w + X) * 3)]; const float qx = ((float)x + .5f) / s - 71.5f, qy = ((float)y + .5f) / s - 72.5f, dx = std::abs(qx * .9993f - qy * .038f), dy = std::abs(qx * .038f + qy * .9993f) /* (the stone lies a little askew) */, e = std::hypot(juce::jmax(0.0f, dx - 41.2f), juce::jmax(0.0f, dy - 41.7f)), A = 1 - sm(6.6f, 8.8f, e), in = 1 - .35f * std::hypot(dx, dy) / 72;
        const int A8 = juce::roundToInt(255 * A); auto put = [&](float v) { return (uint8_t)juce::jlimit(0, A8, juce::roundToInt(A * v)); }; ((juce::PixelARGB *)o.getPixelPointer(x, y))->setARGB((uint8_t)A8, put((float)q[0] * 1.35f + 30 * in), put((float)q[1] * 1.45f + 40 * in), put((float)q[2] * 1.35f + 6 * in)); } }
    hot = pics::finished(im);
}

/* ---- the petals */
void Blossom::fit(double scale)
{
    const auto src = pics::load("petals_png").convertedToFormat(juce::Image::ARGB); const juce::Image::BitmapData in(src, juce::Image::BitmapData::readOnly); const int cw = src.getWidth() / petals::PLACES, ch = src.getHeight() / petals::KINDS, n = juce::jmax(8, juce::roundToInt(petals::CELL * juce::jmin(2.0, scale)));
    for (int k = 0; k < petals::KINDS; k++) for (int f = 0; f < petals::PLACES; f++) {
        std::vector<uint8_t> raw((size_t)(cw * ch * 4)), out((size_t)(n * n * 4)); for (int y = 0; y < ch; y++) for (int x = 0; x < cw; x++) { const auto &c = *(const juce::PixelARGB *)in.getPixelPointer(f * cw + x, k * ch + y); uint8_t *o = &raw[(size_t)((y * cw + x) * 4)]; o[0] = c.getRed(); o[1] = c.getGreen(); o[2] = c.getBlue(); o[3] = c.getAlpha(); }
        pics::scale(raw.data(), cw, ch, cw * 4, out.data(), n, n, 4); auto im = pics::blank(n, n); { const juce::Image::BitmapData o(im, juce::Image::BitmapData::writeOnly); for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) { const uint8_t *c = &out[(size_t)((y * n + x) * 4)]; ((juce::PixelARGB *)o.getPixelPointer(x, y))->setARGB(c[3], juce::jmin(c[0], c[3]), juce::jmin(c[1], c[3]), juce::jmin(c[2], c[3])); } } pic[k][f] = pics::finished(im); }
    auto im = pics::blank(48, 48); { const juce::Image::BitmapData o(im, juce::Image::BitmapData::writeOnly); for (int y = 0; y < 48; y++) for (int x = 0; x < 48; x++) { const float r = std::hypot((float)x - 23.5f, (float)y - 23.5f) / 23.5f; ((juce::PixelARGB *)o.getPixelPointer(x, y))->setARGB((uint8_t)(210 * std::pow(1 - sm(0, 1, r), 1.4f)), 0, 0, 0); } } shade = pics::finished(im);
}
void Blossom::step(float dt, float breath, float burst) { wind.step(dt, breath, burst, [this](juce::Rectangle<int> r) { repaint(r); }); }
void Blossom::paint(juce::Graphics &g)
{
    if (!shade.isValid()) return; g.setImageResamplingQuality(juce::Graphics::mediumResamplingQuality); const auto clip = g.getClipBounds();
    for (auto &p : wind.all) {
        const float a = p.seen(); if (a < .004f || !clip.intersects(p.box())) continue; const float w = p.grow() * petals::CELL; const int f = ((juce::roundToInt(p.tumble) % petals::PLACES) + petals::PLACES) % petals::PLACES; const auto &im = pic[p.kind][f]; if (!im.isValid()) continue;
        const float sw = w * (.36f + p.z / 700); g.setOpacity(a * .75f / (1 + p.z / 60)); g.drawImage(shade, juce::Rectangle<float>(sw, sw * .92f).withCentre({ p.x + 2 + .16f * p.z, p.y + 2.5f + .22f * p.z }));
        g.setOpacity(a); const float s = w / (float)im.getWidth(); g.drawImageTransformed(im, juce::AffineTransform::translation(-.5f * (float)im.getWidth(), -.5f * (float)im.getHeight()).scaled(s).rotated(p.turn).translated(p.x, p.y)); }
}

Breath::Breath(Panel &p) : swtd::BreathKey(p.proc.blower, "WHAT BLOWS THE SHAKUHACHI"), panel(p) {}
void Breath::draw(juce::Graphics &g, const juce::String &says, float level, bool over)
{
    const auto f = panel.font(18.5f, .04f); const float a = juce::GlyphArrangement::getStringWidth(f, "BREATH"), b = juce::GlyphArrangement::getStringWidth(f, says), gap = 12, x = ((float)getWidth() - a - gap - b) * .5f, y = 16;
    g.setColour(GOLD.withAlpha(over ? 1.f : .94f)); panel.write(g, "BREATH", { x + a * .5f, y }, 18.5f, .04f); panel.hotText(g, says, { x + a + gap - 2, y - 17.8f, b + 4, 32 }, 18.5f, .04f, 1);
    if (level >= 0) thread(g, { (float)getWidth() * .5f - 90, y + 18, 180, 2 }, level, GOLD.withAlpha(.20f), EMBER, INK);
}
Panel::Panel(HatschiProcessor &p) : proc(p), window(*this), seal(*this), blows(*this)
{
    setSize(W, H); setOpaque(true);
    { const auto m = pics::data("KaiseiHatschi_ttf"); face = juce::Typeface::createSystemTypefaceFor(m.getData(), m.getSize()); }
    window.setBounds(0, 0, W, 560); addAndMakeVisible(window);
    auto bead = [&](int pr, juce::Rectangle<int> r) { addAndMakeVisible(beads.add(new Bead(*this, pr, r))); }; bead(SCALE, { 699, 20, 95, 30 }); bead(BLACK, { 799, 20, 145, 30 }); bead(SPLIT, { 951, 20, 86, 30 }); bead(MPE, { 1045, 20, 74, 30 });
    for (int i = 0; i < 12; i++) { auto *c = controls.add(new Control(*this, i, rowK[i])); c->setBounds((int)KNOB_X[i % 6] - Control::SIDE / 2, (int)KNOB_Y[i / 6] - Control::SIDE / 2, Control::SIDE, Control::SIDE); addAndMakeVisible(c); }
    help.withZoom().withManual(kManual, "HATSCHI"); help.setBounds(330, 22, 28, 28); addAndMakeVisible(help); kofi.setBounds(366, 22, 28, 28); addAndMakeVisible(kofi);
    blows.setBounds((int)(KNOB_X[2] + KNOB_X[3]) / 2 - 160, 870, 320, 44); addAndMakeVisible(blows);
    seal.setBounds((int)SEAL_X - 72, (int)SEAL_Y - 72, 144, 144); addAndMakeVisible(seal); blossom.setBounds(0, 0, W, H); addAndMakeVisible(blossom);
    entry.setBounds(NAME.reduced(2, 4)); entry.setFont(font(21)); entry.setJustification(juce::Justification::centred); entry.setInputRestrictions(24); entry.setSelectAllWhenFocused(true); entry.setTextToShowWhenEmpty("NAME", EMBER.withAlpha(0.4f));
    entry.setColour(juce::TextEditor::backgroundColourId, Colour(0xff120807)); entry.setColour(juce::TextEditor::outlineColourId, EMBER.withAlpha(0.5f)); entry.setColour(juce::TextEditor::focusedOutlineColourId, EMBER); entry.setColour(juce::TextEditor::textColourId, INK); entry.setColour(juce::TextEditor::highlightColourId, EMBER.withAlpha(0.35f)); entry.setColour(juce::TextEditor::highlightedTextColourId, juce::Colours::white);
    entry.onReturnKey = [this] { done(true); }; entry.onEscapeKey = [this] { done(false); }; addChildComponent(entry); blossom.toFront(false); entry.toFront(false);
    startTimerHz(60);
}
/* the knobs in four groups: a click on their names brings them near */
std::vector<szoom::Section> Panel::sections()
{
    std::vector<szoom::Section> v; for (int row = 0; row < 2; row++) for (int q = 0; q < 6; q += 3) { const float x = KNOB_X[q] - 80, w = KNOB_X[q + 2] - KNOB_X[q] + 160, y = KNOB_Y[row]; v.push_back({ { x, y - 108, w, 194 }, { x + 4, y - 104, w - 8, 22 } }); }
    return v;
}
void Panel::fit(double s)
{
    if (std::abs(s - px) < 1e-4) return;
    px = s; auto at = [s](double v) { return juce::jmax(1, juce::roundToInt(v * s)); }; const int w = at(W), h = at(H), cell = at(Control::SIDE);
    pics::each(4, [&](int i) { if (i == 0) dark = pics::sized("panel_jpg", w, h); else if (i == 1) lit = pics::sized("lit_jpg", w, h); else if (i == 2) turns = pics::sized("turns_jpg", at(12 * 84), at(NTURNS * 84)); else {
        const auto im = pics::load("pointer_png").convertedToFormat(juce::Image::ARGB); const juce::Image::BitmapData q(im, juce::Image::BitmapData::readOnly); const int mw = im.getWidth(), mh = im.getHeight(); std::vector<uint8_t> c((size_t)(mw * mh * 4)); size_t k = 0;
        for (int y = 0; y < mh; y++) for (int x = 0; x < mw; x++) { const auto &z = *(const juce::PixelARGB *)q.getPixelPointer(x, y); c[k++] = z.getRed(); c[k++] = z.getGreen(); c[k++] = z.getBlue(); c[k++] = z.getAlpha(); }
        pointer.w = at(37 * 84); pointer.h = at(84); pointer.p.resize((size_t)(pointer.w * pointer.h * 4)); pics::scale(c.data(), mw, mh, mw * 4, pointer.p.data(), pointer.w, pointer.h, 4); } });
    knobSize = cell; window.fit(dark, lit); seal.fit(dark); blossom.fit(s); back = pics::finished(pics::image(dark)); for (auto *k : controls) k->drawn = -1; repaint();
}
void Panel::write(juce::Graphics &g, const juce::String &t, juce::Point<float> c, float h, float kern, float most) const
{
    auto f = font(h, kern); float w = juce::GlyphArrangement::getStringWidth(f, t) - kern * h; if (w > most) { f = f.withHeight(f.getHeight() * most / w); h *= most / w; w = most; }
    juce::GlyphArrangement a; a.addLineOfText(f, t, c.x - w * .5f, c.y + .335f * h); a.draw(g);
}
void Panel::hotText(juce::Graphics &g, const juce::String &t, juce::Rectangle<float> r, float h, float kern, float level) const
{
    auto f = font(h, kern); const float w = juce::GlyphArrangement::getStringWidth(f, t); if (w > r.getWidth()) f = f.withHeight(f.getHeight() * juce::jmax(.5f, r.getWidth() / w)); g.setFont(f);
    /* its glow: the writing twice out of focus, kept until it says something else */
    const float k = juce::jlimit(.5f, 1.5f, (float)px * .5f), rim = 16; const juce::String key = t + "/" + juce::String(f.getHeight(), 1) + "/" + juce::String(k, 2); auto *at = &glows[0]; for (auto &q : glows) { if (q.key == key) { at = &q; break; } if (q.used < at->used) at = &q; }
    if (at->key != key) {
        const int gw = juce::roundToInt((juce::jmin(w, r.getWidth()) + 2 * rim) * k), gh = juce::roundToInt((h + 2 * rim) * k); auto soft = pics::blank(gw, gh); { juce::Graphics q(soft); q.addTransform(juce::AffineTransform::scale(k)); q.setFont(f); q.setColour(juce::Colours::white); q.drawText(t, juce::Rectangle<float>(0, 0, (float)gw / k, (float)gh / k), juce::Justification::centred, false); }
        const size_t n = (size_t)(gw * gh); std::vector<float> a(n), sum(n); juce::Image::BitmapData b(soft, juce::Image::BitmapData::readWrite); for (int y = 0; y < gh; y++) for (int x = 0; x < gw; x++) a[(size_t)(y * gw + x)] = (float)b.getPixelPointer(x, y)[juce::PixelARGB::indexA];
        auto blur = [&](float sigma) { std::vector<float> c((size_t)(2 * (int)(3 * sigma) + 1)), z(n); const int R = (int)c.size() / 2; float all = 0; for (int i = -R; i <= R; i++) all += c[(size_t)(i + R)] = std::exp(-.5f * (float)(i * i) / (sigma * sigma)); for (auto &v : c) v /= all;
            for (int y = 0; y < gh; y++) for (int x = 0; x < gw; x++) { float v = 0; for (int i = juce::jmax(-R, -x); i <= juce::jmin(R, gw - 1 - x); i++) v += c[(size_t)(i + R)] * a[(size_t)(y * gw + x + i)]; z[(size_t)(y * gw + x)] = v; }
            for (int y = 0; y < gh; y++) for (int x = 0; x < gw; x++) { float v = 0; for (int i = juce::jmax(-R, -y); i <= juce::jmin(R, gh - 1 - y); i++) v += c[(size_t)(i + R)] * z[(size_t)((y + i) * gw + x)]; sum[(size_t)(y * gw + x)] += v * (sigma < 3 * k ? .75f : 1.05f); } }; blur(1.7f * k); blur(5.0f * k);
        for (int y = 0; y < gh; y++) for (int x = 0; x < gw; x++) { const int v = (int)juce::jmin(255.0f, sum[(size_t)(y * gw + x)]); ((juce::PixelARGB *)b.getPixelPointer(x, y))->setARGB((uint8_t)v, (uint8_t)v, (uint8_t)(v * 62 / 255), (uint8_t)(v * 18 / 255)); }
        at->key = key; at->im = pics::finished(soft); }
    at->used = ++glowClock; g.setOpacity(level); g.drawImage(at->im, juce::Rectangle<float>((float)at->im.getWidth() / k, (float)at->im.getHeight() / k).withCentre(r.getCentre()));
    g.setColour(INK.interpolatedWith(juce::Colours::white, .30f).withAlpha(level)); g.drawText(t, r, juce::Justification::centred, false);
}
void Panel::paint(juce::Graphics &g)
{
    if (back.isValid()) exact(g, back, {}, W, 1); else g.fillAll(NIGHT);
    if (!g.getClipBounds().intersects(DISPLAY)) return;
    hotText(g, shown >= 0 ? juce::String(DEF[shown].name) + "   " + shownAs(shown, proc.value(shown)) : note.isNotEmpty() ? note : soundName(), NAME.toFloat().reduced(2, 0), 22, 0.07f, 1);
    auto arrow = [&](juce::Rectangle<int> b, float d) { const auto c = b.getCentre().toFloat(); juce::Path p; p.addTriangle(c.x - d * 5, c.y - 7, c.x - d * 5, c.y + 7, c.x + d * 6, c.y); g.setColour(Colour(0xffff3d12).withAlpha(.042f)); for (float w = 1.5f; w < 17; w += 1.5f) g.strokePath(p, juce::PathStrokeType(w, juce::PathStrokeType::curved)); g.setColour(INK); g.fillPath(p); };
    arrow(PREV, -1); arrow(NEXT, 1); hotText(g, entry.isVisible() ? "OK" : "SAVE", SAVE.toFloat(), 14.5f, 0.05f, .95f);
}
void Panel::show(int p) { shown = p; repaint(DISPLAY.expanded(2)); }
void Panel::say(const juce::String &t, double ms) { note = t; noteEnd = juce::Time::getMillisecondCounterHiRes() + ms; repaint(DISPLAY.expanded(2)); }
void Panel::choose(int i)
{
    if (auto *q = proc.param(SPLIT); q->getValue() > .5f) { swtd::gestureTouch(this, q); q->setValueNotifyingHost(0); }      /* one flute alone */
    auto *p = proc.param(INST); swtd::gestureTouch(this, p); p->setValueNotifyingHost(p->convertTo0to1((float)i)); say(instName(i));
}
/* the row: the built-in sounds, then the player's own */
void Panel::step(int d)
{
    done(false); const auto own = userpresets::names(); const int f = proc.getNumPrograms(), n = f + own.size(); const auto u = proc.userName(); const int at = u.isNotEmpty() && own.contains(u) ? f + own.indexOf(u) : proc.program.load(), to = (at + d + n) % n;
    if (to < f) proc.setCurrentProgram(to); else userpresets::load(proc, own[to - f]);
}
void Panel::askName() { entry.setText(proc.userName(), false); entry.setVisible(true); entry.grabKeyboardFocus(); repaint(DISPLAY); }
void Panel::done(bool keep)
{
    if (!entry.isVisible()) return;
    const auto t = entry.getText(); if (keep && t.trim().isEmpty()) return;
    entry.setVisible(false); repaint(DISPLAY);
    if (keep) { note = userpresets::save(proc, t, proc.userName()).isNotEmpty() ? "SAVED" : "NOT SAVED"; noteEnd = juce::Time::getMillisecondCounterHiRes() + 1300; }
}
void Panel::menu()
{
    enum { ASK = 1, OVER, DEL, OPEN, FACTORY = 100, OWN = 1000 }; const auto u = proc.userName(); const auto own = userpresets::names(); juce::PopupMenu m;
    for (int i = 0; i < proc.getNumPrograms(); i++) m.addItem(FACTORY + i, proc.getProgramName(i), true, u.isEmpty() && i == proc.program);
    if (!own.isEmpty()) { m.addSectionHeader("YOUR SOUNDS"); for (int i = 0; i < own.size(); i++) m.addItem(OWN + i, own[i], true, own[i] == u); }
    m.addSeparator(); if (u.isNotEmpty()) m.addItem(OVER, "Save \"" + u + "\""); m.addItem(ASK, "Save as..."); if (u.isNotEmpty() && own.contains(u)) { juce::PopupMenu d; d.addItem(DEL, "Yes, delete it"); m.addSubMenu("Delete \"" + u + "\"", d); } m.addItem(OPEN, "Open the folder");
    juce::Component::SafePointer<Panel> me(this);
    m.showMenuAsync(juce::PopupMenu::Options().withTargetComponent(this).withTargetScreenArea(localAreaToGlobal(DISPLAY)), [me, own, u](int r) {
        if (me == nullptr || r == 0) return;
        auto &p = me->proc;
        if (r >= OWN) userpresets::load(p, own[r - OWN]);
        else if (r >= FACTORY) p.setCurrentProgram(r - FACTORY);
        else if (r == ASK) me->askName();
        else if (r == OVER) { me->note = userpresets::save(p, u, u).isNotEmpty() ? "SAVED" : "NOT SAVED"; me->noteEnd = juce::Time::getMillisecondCounterHiRes() + 1300; me->repaint(DISPLAY); }
        else if (r == DEL) { userpresets::file(u).moveToTrash(); p.setCurrentProgram(p.program); }
        else if (r == OPEN) { userpresets::folder().createDirectory(); userpresets::folder().startAsProcess(); }
    });
}
juce::String Panel::at(juce::Point<int> p) const { return SAVE.contains(p) ? "SAVE" : NAME.contains(p) ? "THE DISPLAY" : ""; }
void Panel::mouseDown(const juce::MouseEvent &e)
{
    const auto at = e.getPosition();
    if (SAVE.contains(at)) { if (entry.isVisible()) done(true); else askName(); }
    else if (PREV.contains(at)) step(-1);
    else if (NEXT.contains(at)) step(1);
    else if (DISPLAY.contains(at)) menu();
    else done(false);
}
/* the two helpers are gold like the writing */
void Help::paint(juce::Graphics &g)
{
    const auto c = getLocalBounds().toFloat().reduced(1.5f); if (isMouseOver()) { g.setColour(EMBER.withAlpha(.30f)); g.fillEllipse(c); }
    g.setColour(GOLD.withAlpha(.92f)); g.drawEllipse(c.reduced(.8f), 1.8f); if (auto *p = dynamic_cast<Panel *>(getParentComponent())) p->write(g, "?", c.getCentre(), 18, 0);
}
void Cup::paint(juce::Graphics &g)
{
    const auto c = getLocalBounds().toFloat().reduced(1.5f); if (isMouseOver()) { g.setColour(EMBER.withAlpha(.30f)); g.fillEllipse(c); } g.setColour(GOLD.withAlpha(.92f)); g.drawEllipse(c.reduced(.8f), 1.9f);
    const float w = c.getWidth() * .54f, h = w * 14 / 16; const auto b = c.withSizeKeepingCentre(w, h).translated(.6f, .6f); const auto tf = juce::AffineTransform::scale(w / 16, h / 14).translated(b.getX(), b.getY()); juce::Path cup, handle;
    cup.startNewSubPath(1.2f, 3.6f); cup.lineTo(11.8f, 3.6f); cup.lineTo(11.8f, 8.0f); cup.quadraticTo(11.8f, 12.2f, 8.0f, 12.2f); cup.lineTo(5.0f, 12.2f); cup.quadraticTo(1.2f, 12.2f, 1.2f, 8.0f); cup.closeSubPath(); cup.addRoundedRectangle(0.4f, 2.4f, 12.2f, 1.5f, 0.75f);
    handle.startNewSubPath(12, 4.8f); handle.lineTo(13.2f, 4.8f); handle.quadraticTo(15.0f, 4.8f, 15.0f, 6.4f); handle.quadraticTo(15.0f, 8.1f, 13.2f, 8.1f); handle.lineTo(12, 8.1f); g.fillPath(cup, tf); g.strokePath(handle, juce::PathStrokeType(1.7f * w / 16), tf);
}
void Panel::tick(float dt)
{
    float breath = 0;
    if (const int b = proc.beat(); b != beatSeen) { beatSeen = b; quiet = 0; } else quiet += dt;      /* the host stopped asking for sound in the middle of a tone: nobody plays */
    if (quiet < .6f) for (int i = 0; i < 3; i++) breath = juce::jmax(breath, proc.breathOf(i));
    window.step(dt); blows.tick(); seal.step(dt); if (isShowing() || unseen) blossom.step(dt, breath, quiet < .6f ? proc.burst() : 0.0f);
    for (auto *c : controls) { auto *p = proc.param(c->param); if (std::abs(p->getValue() - c->drawn) > 1e-5f) { c->repaint(); if (c->param == shown) repaint(DISPLAY); } else if (proc.midiLearn.isLearning(p->getParameterIndex())) c->repaint(); }
    if (note.isNotEmpty() && juce::Time::getMillisecondCounterHiRes() > noteEnd) { note = {}; repaint(DISPLAY); }
    if (seen != soundName()) { seen = soundName(); repaint(DISPLAY); }
}
void Panel::timerCallback() { const double now = juce::Time::getMillisecondCounterHiRes(); const float dt = last > 0 ? (float)juce::jlimit(0.001, 0.05, (now - last) * 0.001) : 0.016f; last = now; tick(dt); }

HatschiEditor::HatschiEditor(HatschiProcessor &p) : AudioProcessorEditor(p), panel(p), zoom(*this, panel, Panel::W, Panel::H, INK, NIGHT), proc(p)
{
    addAndMakeVisible(panel); zoom.setSections(Panel::sections());
    setResizable(true, true); setResizeLimits(Panel::W * 2 / 5, Panel::H * 2 / 5, Panel::W * 2, Panel::H * 2); getConstrainer()->setFixedAspectRatio((double)Panel::W / Panel::H);
    const bool kept = proc.uiScale > 0.1; double s = kept ? proc.uiScale : winsize::last(0);
    if (auto *d = juce::Desktop::getInstance().getDisplays().getPrimaryDisplay()) { const auto a = d->userArea; const double part = s > 0.1 ? 0.92 : 0.70, most = juce::jmin(a.getWidth() * part / Panel::W, a.getHeight() * part / Panel::H); s = s > 0.1 ? juce::jmin(s, most) : juce::jmin(1.0, most); }
    if (s <= 0.1) s = 0.8;
    s = juce::jlimit(0.4, 2.0, s); setSize(juce::roundToInt(Panel::W * s), juce::roundToInt(Panel::H * s)); ready = true; sharp();
    tips = std::make_unique<swtd::Tips>(this, "hatschi", kTips);
    tips->setFinder([this](juce::Component &c, juce::Point<int> at) {
        swtd::Found f; if (auto *k = dynamic_cast<ht_ui::Control *>(&c)) { f.param = proc.param(k->param); f.label = DEF[k->param].name; }
        else if (auto *b = dynamic_cast<ht_ui::Bead *>(&c)) f.label = DEF[b->param].name;
        else if (&c == &panel.window) f.label = Night::onDisc(at) != Night::NOWHERE ? "THE MOON" : "THE FLUTE";
        else if (&c == &panel.seal) { f.param = proc.param(NOW); f.label = "HAKUSHON"; }
        else if (&c == &panel.blows) f.label = "BREATH";
        else if (&c == &panel) f.label = panel.at(at);
        return f; });
    values = std::make_unique<swtd::ValueEntry>(this, *tips);
    welcome::firstRun("HATSCHI", false);
    if (welcome::pending("HATSCHI")) {
        welcome::Card::Info i; i.plugin = "HATSCHI"; i.title = "HATSCHI"; i.signature = { "MOON OVER FUJI", "SNOW ON CEDAR", "HAY FEVER" }; i.glow = EMBER;
        card = std::make_unique<welcome::Card>(i); card->onClose = [me = juce::Component::SafePointer<HatschiEditor>(this)] { if (me != nullptr) me->card.reset(); }; addAndMakeVisible(*card); card->setBounds(getLocalBounds());
    }
}
HatschiEditor::~HatschiEditor() { stopTimer(); if (proc.uiScale > 0.1) winsize::remember(proc.uiScale); }
double HatschiEditor::wanted() const
{
    double screen = 1; if (auto *d = juce::Desktop::getInstance().getDisplays().getDisplayForRect(getScreenBounds())) screen = d->scale;
    return juce::jlimit(0.3, 2.5, (double)getWidth() / Panel::W * screen * (double)juce::jmax(0.1f, juce::Component::getApproximateScaleFactorForComponent(this)));
}
void HatschiEditor::timerCallback()      /* also when the window moves to a screen with other pixels; under a section zoom the pictures are made larger, once it has arrived */
{
    const double s = wanted(), at = zoom.zoomedSection() < 0 ? s : juce::jlimit(s, juce::jmax(s, 2.0), s * panel.getTransform().mat00 * Panel::W / juce::jmax(1, getWidth()));
    if (std::abs(at - nearBefore) < 1e-4 || nearBefore <= 0) panel.fit(at);
    nearBefore = at; startTimer(150);
}
void HatschiEditor::resized()
{
    const float s = (float)getWidth() / (float)Panel::W; panel.setTopLeftPosition(0, 0); zoom.resized(); if (card != nullptr) card->setBounds(getLocalBounds());
    if (ready) { proc.uiScale = s; startTimer(160); }       /* while it is drawn larger the pictures only stretch */
}
