/// @file scan_display.hpp
/// @brief Compose indexed LCARS graphics with live or recorded camera samples.
#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <string_view>

#include "antonio.hpp"
#include "display.hpp"
#include "navigation.hpp"

namespace scan {
/// @brief Draw scan pages and the simulated transport sequence on both displays.
///
/// Each instance owns a four-bit indexed image and one native RGB565 row.
/// Keep it off the task stack. An output must consume line() synchronously.
/// The camera is sampled during composition and never retained by this class.
///
/// \section lcars_example Example
/// \snippet graphics.cpp scan example
class ScanDisplay {
  enum Ink : uint8_t { Black, Grid, Violet, Lilac, Ice, Gold, Red, White, Sea, Dim, Mid, Pale };
  static constexpr std::array<uint16_t, 12> kColors{display::kBackground,
                                                    0x2129,
                                                    0x52d2,
                                                    0xc51f,
                                                    0x97ff,
                                                    0xfd48,
                                                    0xfb46,
                                                    0xffbc,
                                                    0x5e59,
                                                    0x10c6,
                                                    0x32d0,
                                                    0x5557};
  static_assert(kColors.size() == Pale + 1 && kColors.size() <= 16);
  static constexpr int kStride = display::kWidth / 2;
  static_assert(display::kWidth % 2 == 0);
  static constexpr espp::render2d::widgets::Theme kRadarTheme{
      .grid = Grid, .muted = Violet, .accent = Sea, .highlight = Ice};
  static constexpr espp::render2d::widgets::Theme kSpectrumTheme{
      .grid = Black, .muted = Grid, .accent = Ice, .highlight = Gold};
  // The frame draws into the same four-bit buffer as the instruments.
  static constexpr auto kScreen = make_screen({.background = Black,
                                               .header = Lilac,
                                               .footer = Gold,
                                               .accent = Ice,
                                               .muted = Red,
                                               .text = White});
  // Keep the optical center of the 240-pixel sensor view at the center of the LCARS body.
  // Only the display crop changes. All projection and lock math stays in camera coordinates.
  static constexpr auto kBody = kScreen.layout().body;
  static constexpr int kOffset = kBody.x + kBody.width / 2 - display::kWidth / 2;
  static constexpr bool in_view(int x, int y) {
    return x >= kBody.x && x < kBody.x + kBody.width && y >= 30 && y < 200;
  }
  static constexpr float kTau = espp::render2d::kTau;

  // Raster clips each run. Only its first and last bytes can share a pixel
  // with a previous draw call. The left pixel occupies the low nibble.
  void fill_run(int x, int y, int count, uint16_t ink) {
    auto *dest = indices_.data() + y * kStride + x / 2;
    if (x & 1) {
      *dest = (*dest & 0x0f) | (ink << 4);
      ++dest;
      --count;
    }
    std::fill_n(dest, count / 2, static_cast<uint8_t>(ink * 0x11));
    if (count & 1)
      dest[count / 2] = (dest[count / 2] & 0xf0) | ink;
  }

  auto canvas() {
    using namespace espp::render2d;
    return Raster(
        Rect{kBody.x - kOffset, kBody.y, kBody.width, kBody.height},
        [this](int x, int y, int count, uint16_t ink) { fill_run(x + kOffset, y, count, ink); });
  }

  auto frame_canvas() {
    using namespace espp::render2d;
    return Raster(Rect{0, 0, display::kWidth, display::kHeight},
                  [this](int x, int y, int count, uint16_t ink) { fill_run(x, y, count, ink); });
  }

  void box(int x, int y, int width, int height, int ink) {
    canvas().fill({x, y, width, height}, ink);
  }

  void dot(int x, int y, int ink) { canvas().dot(x, y, ink); }
  void line(int x, int y, int end_x, int end_y, int ink) { canvas().line(x, y, end_x, end_y, ink); }

  void arc(int x, int y, int radius, float start, float sweep, int ink, int width = 1) {
    canvas().arc(x, y, radius, start, sweep, ink, width);
  }

  void bracket(int x, int y, int radius) {
    espp::render2d::instruments::Target{.center = {x, y}, .radius = radius}.draw(canvas(), Ice);
  }

  void text(int x, int y, std::string_view message, int ink) {
    espp::render2d::widgets::Label{.at = {x, y}, .font = antonio::kFont16}.draw(canvas(), message,
                                                                                ink);
  }

  template <typename Output, typename Compose> void present(Output &out, Compose &&compose) {
    out.window(0, display::kHeight);
    for (int y = 0; y < display::kHeight; ++y) {
      for (int x = 0; x < display::kWidth; x += 2) {
        const auto pair = indices_[y * kStride + x / 2];
        row_[x] = compose(x, y, pair & 0x0f);
        row_[x + 1] = compose(x + 1, y, pair >> 4);
      }
      out.line(y, row_.data());
    }
  }

  void life(const ScanFrame &f, float t, int phase) {
    espp::render2d::instruments::Radar{.center = {120, 114}, .radius = 76}.draw(canvas(), t * 2.4f,
                                                                                kRadarTheme);
    if (f.holo) {
      int x = 117 + int(33 * sinf(t * .67f)), y = 103 + int(15 * cosf(t * .9f));
      for (int i = 0; i < std::min(phase, 58); i++) {
        float r = sqrtf(float(i)) * 2;
        box(x + int(r * cosf(2.4f * i)), y + int(1.4f * r * sinf(2.4f * i)), 3, 3,
            i % 4 ? Gold : White);
      }
      bracket(x, y, 40 - std::min(phase, 54) / 3);
    } else if (f.echo == Echo::Motion) {
      arc(120, 114, 22 + phase % 49, 0, kTau, Gold, 3);
      box(115, 109, 11, 11, Red);
    }
    snprintf(result_, sizeof result_, "%s",
             f.holo ? (f.acquired() ? "COMM BADGE 07" : "RESOLVING") : echo_text(f.echo));
    snprintf(detail_, sizeof detail_, "%s", f.holo ? "SIM BIO 07" : "RADAR / TOF");
    if (f.holo)
      snprintf(value_, sizeof value_, "MATCH %d%%", std::min(100, phase * 100 / 58));
    else if (f.nearest)
      snprintf(value_, sizeof value_, "%d MM MIN", f.nearest);
    else
      strcpy(value_, f.tof ? "NO RANGE" : "NO TOF");
  }

  void geology(const ScanFrame &f, float t) {
    int peak = -1, bx = 0, by = 0;
    for (int j = 0; j < 8; j++)
      for (int i = 0; i < 8; i++) {
        int d = f.mm[j * 8 + i];
        if (!d && !f.holo)
          continue;
        float dx = i - 4 - 1.5f * sinf(t * .75f), dy = j - 3;
        int h = f.holo ? int(10 + 45 * expf(-.34f * (dx * dx + dy * dy)) + 3 * sinf(i + j + t))
                       : 6 + std::max(0, 48 - (d - f.nearest) / 12);
        int x = 119 + 13 * (i - j), y = 94 + 7 * (i + j);
        box(x - 5, y - h, 11, h, Violet);
        box(x + 2, y - h, 4, h, Mid);
        box(x - 5, y - h, 11, 5, h >= 42 ? Gold : h > 27 ? Lilac : Ice);
        if (h > peak) {
          peak = h;
          bx = x;
          by = y - h;
        }
      }
    if (peak >= 0) {
      line(bx, by, bx, 39, Gold);
      line(25, 39, bx, 39, Gold);
      text(23, 42, f.holo ? "DL 07" : "MIN", Gold);
    }
    strcpy(result_, f.holo     ? "DILITHIUM SEAM"
                    : !f.tof   ? "NO TOF"
                    : !f.zones ? "NO RETURNS"
                               : "SURFACE / 8X8");
    if (f.holo) {
      strcpy(detail_, "SIM GEO");
      snprintf(value_, sizeof value_, "ORE %d%%", peak + 32);
    } else {
      snprintf(detail_, sizeof detail_, "%d/64 VALID", f.zones);
      if (f.nearest)
        snprintf(value_, sizeof value_, "%d MM MIN", f.nearest);
    }
  }

  void space(const ScanFrame &f, float t) {
    for (int i = 20; i < 230; i += 20)
      line(i, 55, i, 170, Grid);
    for (int j = 55; j <= 170; j += 23)
      line(17, j, 221, j, Grid);
    if (f.holo) {
      float delta = f.variance();
      for (int k = 0; k < 2; k++) {
        std::array<float, 203> trace;
        for (int i = 18; i < 221; ++i) {
          int offset = int(35 * sinf(i * .096f - t * 3 + k * delta) + 9 * sinf(i * .2f - t));
          trace[i - 18] = (50 - offset) / 100.f;
        }
        espp::render2d::instruments::scope(canvas(), {18, 63, 203, 101}, trace, k ? Gold : Ice);
      }
      text(19, 36, "REF 01", Ice);
      text(167, 36, "SIG 02", Gold);
      strcpy(result_, f.acquired() ? "IN PHASE" : "PHASE DRIFT");
      strcpy(detail_, "SIM / 047");
      snprintf(value_, sizeof value_, "%d DEG", int(delta * 57.3f));
      meter(1 - delta / 3.6f);
    } else {
      text(20, 36, "WI-FI / RSSI", Ice);
      std::array<float, 32> levels{};
      for (size_t i = 0; i < levels.size(); ++i)
        if (f.history[i])
          levels[i] = (106 + int(f.history[i])) * .01f;
      espp::render2d::instruments::spectrum(canvas(), {23, 70, 192, 100}, levels, kSpectrumTheme);
      int n = f.history.back();
      strcpy(detail_, "WI-FI MAX");
      strcpy(result_, !f.radio ? "RF OFF" : !n ? "NO SIGNAL" : "PEAK RSSI");
      if (n)
        snprintf(value_, sizeof value_, "%d DBM", n);
      box(18 + int(f.tick % 50) * 4, 181, 5, 8, Lilac);
    }
  }

  void meter(float p) {
    espp::render2d::widgets::Segments{.bounds = {20, 187, 203, 9}, .count = 29, .gap = 2}.draw(
        canvas(), p, {.muted = Grid, .accent = Lilac});
  }

  void tracking(const ScanFrame &f, float t, float p) {
    int x = f.target_x, y = f.target_y;
    bool locked = f.acquired();
    unsigned elapsed = f.tick - f.locked_at;
    // Stationary boresight and three counter-rotating gates.
    for (int i = 0; i < 3; i++) {
      float a = i * kTau / 3 + t * .58f;
      arc(120, 115, 66, a, 1.57f, i ? Lilac : Gold, 3);
      float turn = locked ? 0 : t * (1 - p);
      arc(x, y, 18 + i * 8 + int((1 - p) * 19), i * kTau / 3 - turn, 1.67f, locked ? Sea : Ice, 2);
    }
    for (int i = 0; i < 64; i++) {
      auto spot = f.spots[i];
      if (!spot.x)
        continue;
      bool near = f.foreground(i);
      int r = near ? 2 : 1;
      box(spot.x - r - 1, spot.y - r - 1, 2 * r + 3, 2 * r + 3, Dim);
      box(spot.x - r, spot.y - r, 2 * r + 1, 2 * r + 1, near ? (locked ? Sea : Gold) : Lilac);
      if (near) {
        int dy = (f.tick + unsigned(i * 7)) % 12;
        box(spot.x - 1, spot.y - 4 - dy, 2, 2, dy < 6 ? White : Ice);
      }
    }
    if (f.center) {
      int r = f.radius + int((1 - p) * 6);
      int l = std::max(10, x - r), right = std::min(228, x + r);
      int top = std::max(28, y - r), bottom = std::min(183, y + r);
      for (int a : {l, right})
        for (int b : {top, bottom}) {
          int u = a == l ? a : a - 10, v = b == top ? b : b - 10;
          box(u - 1, b - 1, 14, 5, Dim);
          box(a - 1, v - 1, 5, 14, Dim);
          box(u, b, 13, 3, locked ? Sea : White);
          box(a, v, 3, 13, locked ? Sea : White);
        }
    }
    if (locked && elapsed < 6)
      arc(x, y, 16 + elapsed * 8, 0, kTau, White, 3);
    box(17, 184, 205, 15, Dim);
  }

  void transport(const ScanFrame &f, float t, int phase) {
    float p = f.holo ? std::min(1.f, phase / 68.f) : f.stable / 8.f;
    if (f.holo) {
      const int x = 120 + int(44 * sinf(t * 2) * (1 - p));
      const int y = 110 + int(24 * cosf(t) * (1 - p));
      for (int i = 0; i < 65; i++)
        box(x + int(cosf(i * 2.4f) * (i % 13)), y + int((i * 7 + f.tick * 3) % 39) - 19, 2, 3,
            i % 2 ? Gold : White);
      for (int i = 0; i < 3; i++) {
        float a = i * kTau / 3 + t * (1 - p);
        arc(120, 110, 68, a, 1.87f, i ? Lilac : Gold, 4);
        arc(x, y, 26 + i * 10 + int((1 - p) * 17), -a, 1.82f, Ice, 3);
      }
      bracket(120, 110, 29);
    } else if (f.camera)
      tracking(f, t, p);
    meter(p);
    if (f.holo) {
      strcpy(result_, p >= 1 ? "PATTERN LOCK" : "ACQUIRING");
      snprintf(detail_, sizeof detail_, "GATES %d/3", int(p * 3));
    } else {
      strcpy(result_, !f.camera    ? "NO CAMERA"
                      : !f.tof     ? "NO TOF"
                      : f.rate < 0 ? "NO IMU"
                      : !f.center  ? "NO TARGET"
                      : !f.aimed() ? "CENTER TARGET"
                      : f.rate > 8 ? "HOLD STEADY"
                      : p >= 1     ? "PATTERN LOCK"
                                   : "ACQUIRING");
      if (f.center)
        snprintf(detail_, sizeof detail_, "%d MM", f.center);
      else
        strcpy(detail_, "-- MM");
    }
    snprintf(value_, sizeof value_, "STABLE %d/8", int(p * 8));
  }
  std::array<uint8_t, kStride * display::kHeight> indices_{};
  std::array<uint16_t, display::kWidth> row_{};
  char result_[22]{}, detail_[22]{}, value_[22]{};

public:
  /// @brief Draw one frame of a simulated transport, independent of display refresh rate.
  /// @param out Synchronous TFT and OLED sink.
  /// @param ms Elapsed time since acceptance in milliseconds.
  /// @param f Locked target and animation state.
  /// @param feed Return native RGB565 at (x, y) given overlay ink and the removal mask.
  template <typename Output, typename Feed>
  void beam(Output &out, unsigned ms, const ScanFrame &f, Feed &&feed) {
    indices_.fill(0);
    float t = ms * .001f;
    auto ramp = [](float v) { return std::clamp(v, 0.f, 1.f); };
    float charge = ramp(t / .6f), dissolve = ramp((t - .55f) / 1.8f),
          depart = ramp((t - 2.32f) / .98f);
    int level = std::min(100, int(ms / 34));
    const char *phase = t < .55f    ? "ENERGIZING"
                        : t < 2.35f ? "DEMATERIALIZE"
                        : t < 3.4f  ? "IN TRANSIT"
                                    : "COMPLETE";
    int cx = f.target_x, cy = f.target_y, rx = f.half_width, ry = f.half_height;
    int front = cy + ry + 10 - int((2 * ry + 20) * dissolve);
    if (!f.holo) {
      // Leave the target visible through the filaments. Sweep the locked area
      // from the base up, carrying a cloud of bright fragments off the screen.
      int bottom = std::min(184, cy + ry), top = std::max(40, cy - ry);
      if (t < 3.3f && bottom > top) {
        int width = int((rx + 5) * (1 - depart));
        for (int y : {top, bottom})
          for (int i = 0; i < 240; i++) {
            float angle = i * kTau / 240;
            if ((i + ms / 10) % 60 < 49)
              box(cx + int(width * cosf(angle)), y + int(6 * sinf(angle)), 2, 2,
                  i % 13 ? Ice : White);
          }
        // Four full periods keep the phase positive for the leftmost filament.
        for (int i = -6; i <= 6; i++) {
          int x = cx + i * width / 6;
          for (int y = bottom - int((bottom - top) * charge); y < bottom; y++)
            if ((y + static_cast<int>(ms / 9) + i * 21 + 4 * 37) % 37 < 12)
              dot(x, y, (i + int(ms / 75)) % 4 ? Violet : Ice);
        }
        uint32_t seed = 179;
        auto random_word = [&]() { return (seed = 1664525u * seed + 1013904223u) >> 16; };
        for (int i = 0; i < 540; i++) {
          int y = bottom - random_word() % (bottom - top);
          int x = cx + (int(random_word() % 201) - 100) * width / 110;
          int rise = std::max(0, y - front) * (random_word() % 100) / 128;
          if (y < front - 9 && i > 45)
            continue;
          y -= rise + int(depart * 140);
          if (y >= 31)
            box(x, y, 2, rise ? 4 : 2, (i + ms / 50) % 5 ? (i % 3 ? Ice : Gold) : White);
        }
        if (front >= top && front <= bottom)
          box(cx - rx, front, 2 * rx, 2, White);
      }
    } else {
      for (int x = 30; x < 230; x += 18)
        line(x, 35, x, 179, Dim);
      for (int y = 40; y < 180; y += 18)
        line(18, y, 221, y, Dim);
      // Foreshortened emitter rings above and below the target.
      for (int end : {39, 165})
        for (int j = 0; j < 3; j++) {
          float r = 51 + j * 7 + 4 * sinf(5 * t + j);
          for (int i = 0; i < 430; i++) {
            float a = kTau * i / 430;
            int x = 120 + int(r * cosf(a)), y = end + int((7 + j * 2) * sinf(a));
            if ((i + int(t * 80) + j * 35) % 107 < 86)
              box(x, y, 2, 2, j == 1 ? Ice : Violet);
          }
        }
      if (t < 3.4f) {
        for (int i = -10; i <= 10; i++) {
          int x = 120 + int(i * 4.8f * (1 - .8f * depart));
          int h = int(123 * charge * (1 - depart));
          int y = 42 + int((1 - charge) * 123);
          box(x - 2, y, 4, h, Mid);
          box(x, y, 1, h, (i + int(t * 18)) % 4 == 0 ? Ice : Violet);
        }
        // Repeatable point cloud. Each particle rises at its own velocity.
        uint32_t seed = 71;
        auto random_word = [&]() {
          seed = 1664525u * seed + 1013904223u;
          return seed >> 16;
        };
        for (int i = 0; i < 840; i++) {
          float a = (int(random_word() % 2001) - 1000) * .001f;
          float y = (random_word() % 124);
          float depth = (random_word() % 1000) * .001f;
          float r = (y < 16 ? 19 : y < 24 ? 25 : y < 98 ? 31 : 23);
          bool free = depth < dissolve;
          if (free) {
            y -= ((dissolve - depth) * (.4f + depth) * 84 + depart * 125);
            r += 12 * sinf(depth * 7 + t * 3);
          }
          int u = 120 + int(a * r * (1 - depart * .85f)), v = 42 + int(y);
          if (v < 36 || v > 166)
            continue;
          int ink = (i + int(t * 23)) % 7 == 0 ? White : free ? Ice : i % 3 ? Gold : Lilac;
          box(u, v, 2, free ? 4 : 2, ink);
        }
        int sweep = 163 - int(120 * dissolve);
        if (t > .54f && t < 2.35f)
          box(74, sweep, 92, 2, White);
      } else {
        arc(120, 103, 33, 0, kTau, Sea, 3);
        for (int i = 0; i < 4; i++) {
          line(102, 102 + i, 115, 115 + i, White);
          line(115, 115 + i, 139, 88 + i, White);
        }
      }
    }
    meter(level * .01f);
    auto screen = kScreen;
    screen.select(Page::Transport);
    screen.draw_frame(frame_canvas(), {.badge = "SIM",
                                       .message = phase,
                                       .action = espp::lcars::Visibility::Hidden,
                                       .badge_color = Gold,
                                       .tick = ms / 100});
    present(out, [&](int x, int y, int index) -> uint16_t {
      if (!f.holo && in_view(x, y)) {
        x -= kOffset;
        int noise = ((x * 73 ^ y * 37 ^ x * y) & 15) - 8;
        bool gone = std::abs(x - cx) <= rx && std::abs(y - cy) <= ry && y >= front + noise;
        return feed(x, y, index == Black ? 0 : kColors[index], gone);
      }
      return kColors[index];
    });
    char percent[16];
    snprintf(percent, sizeof percent, "%d%%", level);
    out.oled("SIM / BEAM", phase, percent, level == 100 ? "TRANSFER OK" : "BUFFER 01");
  }

  /// @brief Present a stored preview or a scan that does not need a live camera.
  /// @param out Synchronous TFT and OLED sink.
  /// @param f Current or saved scan.
  /// @param hold Display the hold marker.
  /// @param recall Display the log marker and hide the transport action.
  /// @param status Text for the last OLED line.
  template <typename Output>
  void draw(Output &out, const ScanFrame &f, bool hold, bool recall, const char *status) {
    draw(out, f, hold, recall, status, [&f](int x, int y, uint16_t ink) {
      if (ink)
        return ink;
      int shade = f.image[(y - 30) / 10 * 24 + x / 10];
      return kColors[shade == 3 ? Ice : Dim + shade];
    });
  }

  /// @brief Present a live scan. The feed returns native RGB565 for (x, y, overlay).
  /// @details An overlay of zero passes the camera sample through unchanged.
  template <typename Output, typename Feed>
  void draw(Output &out, const ScanFrame &f, bool hold, bool recall, const char *status,
            Feed &&feed) {
    indices_.fill(0);
    strcpy(value_, "--");
    int phase = f.phase();
    float t = f.seconds();
    switch (f.page) {
    case Page::Life:
      life(f, t, phase);
      break;
    case Page::Geology:
      geology(f, t);
      break;
    case Page::Subspace:
      space(f, t);
      break;
    case Page::Transport:
      transport(f, t, phase);
      break;
    default:
      return;
    }
    auto screen = kScreen;
    screen.select(f.page);
    screen.draw_frame(frame_canvas(), {.badge = f.holo ? "SIM" : "SCI",
                                       .message = result_,
                                       .tag = recall ? "LOG"
                                              : hold ? "HOLD"
                                                     : "",
                                       .action = availability(f, recall),
                                       .badge_color = f.holo ? Gold : Ice,
                                       .tick = f.tick});
    present(out, [&](int x, int y, int index) -> uint16_t {
      if (f.page == Page::Transport && !f.holo && f.camera && in_view(x, y))
        return feed(x - kOffset, y, index == Black ? 0 : kColors[index]);
      return kColors[index];
    });
    out.oled(recall   ? (f.holo ? "SIM RECALL" : "SCI RECALL")
             : hold   ? (f.holo ? "SIM HOLD" : "SCI HOLD")
             : f.holo ? "HOLODECK"
                      : "SCIENCE",
             detail_, value_, status);
  }
};
} // namespace scan
