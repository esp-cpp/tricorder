/// @file simulator.hpp
/// @brief Share input handling, measurements and display output between QEMU and WebAssembly.
#pragma once

#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstring>

#include "../../main/depth.hpp"
#include "../../main/scan_display.hpp"
#include "preview.hpp"
#include "target.hpp"

/// @brief One independent instrument with persistent display buffers per session.
///
/// One instrument per QEMU guest or browser tab. The adapters supply debounced
/// keys and consume the same native-endian RGB565 frames and telemetry.
template <typename Pixel> struct Simulator {
  static_assert(sizeof(Pixel) == 2);
  Pixel tft[240 * 240]{}, oled[128 * 64]{};
  char state[128]{}, csv[160]{};
  survey::Panel panel;
  scan::Transfers transfers;
  // Inclusive start, exclusive end for each eight-row TFT strip. A zero end is clean.
  uint16_t spans[scan::display::kHeight / scan::display::kStripHeight][2]{};
  scan::ScanDisplay lcars;
  scan::DepthView depth;
  bool holo = false;
  using Page = scan::Page;
  Page page = Page::Field;
  scan::Trace trace;
  bool motion = false, radar_ok = true, camera_ok = true;
  int locked_reading = 0;
  int warm = 0, depth_mode = 0;
  bool frozen = false, rf = true, closed = false, scans = true;
  int volume = 20, sample = 0, reading = 0;

  /// @brief Apply one key or timer tick, then publish changed TFT spans and OLED pixels.
  void step(char key) {
    using namespace survey;
    for (auto &span : spans) {
      span[0] = 240;
      span[1] = 0;
    }
    auto write = [this](int x, int y, const uint16_t *data, int width) {
      if (x < 240) {
        auto &span = spans[y / scan::display::kStripHeight];
        span[0] = std::min<int>(span[0], x);
        span[1] = std::max<int>(span[1], x + width);
      }
      auto *dst = x < 240 ? tft + y * 240 + x : oled + (y - 88) * 128;
      memcpy(static_cast<void *>(dst), data, width * 2);
    };
    Preview screen(write, transfers);
    constexpr char controls[] = "apstxfnrkie";
    static_assert(sizeof(controls) == Count + 1);
    auto previous = page;
    auto now = beam_clock();
    panel.beam_time(now);
    if (panel.beaming) {
      if (strchr("zmtx1234", key))
        panel.finish_beam(true);
      else
        key = '.';
    }
    if (key == 'a' && !closed &&
        scan::requests_transport(page, panel.live.frame, panel.reviewing) &&
        panel.energize(page, holo, now)) {
      locked_reading = reading;
      frozen = false;
      key = 0;
    }
    if (key == 'z')
      closed = !closed;
    else if (!closed) {
      if (key == 'N' || key == 'l') {
        panel.act(Accept);
        holo = !holo;
        if (!scan::away(page))
          page = Page::Life;
        panel.message = holo ? "HOLO" : "SCIENCE";
      }
      if (key >= '1' && key <= '4') {
        panel.act(Accept);
        page = scan::kPages[static_cast<size_t>(Page::Life) + key - '1'].id;
      }
      if (key == 'm')
        page = scan::next(page);
      if (key == 'b')
        depth_mode = (depth_mode + 1) % 3;
      if (key == 'q')
        page = Page::Attitude;
      if (key == 'j')
        page = Page::Inertial;
      if (key == 'y')
        page = Page::Overlay;
      if (key == 'v')
        page = Page::Depth;
      if (key == 'c')
        page = Page::Camera;
      if (key == 'd')
        page = Page::Presence;
      if (key == 'g')
        motion = !motion;
      if (key == 'u')
        camera_ok = !camera_ok;
      if (key == 'o') {
        radar_ok = !radar_ok;
        warm = 2;
      }
      if (key == 'h')
        frozen = !frozen;
      if (key == 'w')
        rf = !rf;
      if (key == 'F' || key == 'R' || key == 'T' || key == 'P') {
        panel.act(Accept);
        if (key == 'T')
          panel.message = "PLAY";
        else if (key == 'P') {
          scans = !scans;
          panel.message = scans ? "SOUND ON" : "QUIET";
        } else {
          volume += key == 'F' ? 10 : -10;
          if (volume < 0)
            volume = 0;
          if (volume > 30)
            volume = 30;
          static const char *levels[] = {"MUTED", "VOL 10", "VOL 20", "VOL 30"};
          panel.message = levels[volume / 10];
        }
      }
      if (key && strchr(controls, key)) {
        if (panel.act(static_cast<Action>(strchr(controls, key) - controls)))
          page = scan::next(page);
      }
      if (key == '.')
        ++sample;
      if (!frozen)
        reading = sample;
      strcpy(panel.live.humidity, "48.2 % RH");
      if (!scan::away(page))
        panel.live.frame.page = Page::Field;
      snprintf(panel.live.temp, sizeof panel.live.temp, "%d.%d C", 22 + reading / 10 % 4,
               reading % 10);
      snprintf(panel.live.light, sizeof panel.live.light, "%d LX", 300 + (reading * 17) % 270);
      snprintf(panel.live.axes, sizeof panel.live.axes, "%d -8 998", 12 + reading % 40);
      if (rf)
        snprintf(panel.live.rf, sizeof panel.live.rf, "-%d DBM", 50 + sample % 24);
      else
        strcpy(panel.live.rf, "RF OFF");
    }
    const auto &v = panel.shown();
    const auto &b = panel.bank();
    char status[22];
    snprintf(status, sizeof status, "%c %u/%u %s", panel.selected ? 'E' : 'I',
             panel.reviewing ? b.cursor + 1 : 0, b.size, panel.message);
    screen.lines = screen.pages = 0;
    if (closed) {
      transfers.invalidate();
      for (auto &span : spans) {
        span[0] = 0;
        span[1] = 240;
      }
      memset(static_cast<void *>(tft), 0, sizeof tft);
      memset(static_cast<void *>(oled), 0, sizeof oled);
    } else {
      auto shown = panel.reviewing || panel.alert ? Page::Field : page;
      if (panel.beaming) {
        // Keep the acquired canister in place while its display continues to scan.
        Target scene{locked_reading};
        auto f = v.frame;
        // Known silhouette and bench shadow, including the area between ToF rays.
        f.target_x = 120 + scene.offset();
        f.target_y = 121;
        f.half_width = 44;
        f.half_height = 56;
        lcars.beam(screen, panel.beam_time(now), f, [&](int x, int y, uint16_t ink, bool gone) {
          if (ink)
            return uint16_t(ink | 1);
          int dx = x - 120, dy = y - 165;
          bool erase = gone && (scene.hit(x, y) || dx * dx + 16 * dy * dy < 1800);
          return uint16_t((scene.pixel(x, y, erase, reading) & 0xfffc) | (erase ? 2 : 0));
        });
      } else if (panel.reviewing && !panel.alert && scan::away(v.frame.page)) {
        lcars.draw(screen, v.frame, false, true, status);
      } else if (scan::away(shown)) {
        auto &f = panel.live.frame;
        bool enter = f.page != shown || f.holo != holo;
        if (enter || (!frozen && key == '.'))
          f.advance(shown, holo);
        if (!holo && (enter || !frozen)) {
          if (shown == Page::Life) {
            if (enter || key == 'z' || key == 'o')
              warm = 2;
            if (key == '.' && warm)
              --warm;
            f.echo = !radar_ok ? scan::Echo::Offline
                     : warm    ? scan::Echo::Warming
                     : motion  ? scan::Echo::Motion
                               : scan::Echo::Clear;
          }
          if (shown == Page::Subspace) {
            if (enter || key == '.' || key == 'w')
              f.signal(rf, -50 - sample % 24);
          } else {
            scan::Ranges ranges{};
            const int drift = reading % 18;
            const int shift = drift - std::clamp(drift, 4, 14);
            for (int i = 0; !depth_mode && i < 64; i++) {
              int dx = i % 8 - 3 - shift, dy = i / 8 - 3;
              ranges[i] = dx * dx + dy * dy < 5 ? 540 + dy * 10 : 1400 + 30 * (i % 8);
            }
            if (shown == Page::Transport) {
              Target target{reading};
              if (!depth_mode)
                for (int i = 0; i < 64; i++)
                  ranges[i] = target.range(i);
              f.preview(camera_ok, target.moving() ? 37 : 2,
                        [&](int x, int y) { return target.pixel(x, y); });
            }
            f.measure(ranges, depth_mode != 2, key == '.');
          }
        }
        lcars.draw(screen, f, frozen, false, status, Target{reading});
      } else if (shown == Page::Attitude) {
        trace = {};
        float t = reading * .19f;
        scan::Axis up = scan::Axis{.46f * sinf(t), .42f * cosf(t), 1}.unit();
        auto right = scan::Axis{0, 1, 0}.cross(up).unit();
        auto forward = up.cross(right);
        auto north = forward * cosf(t) - right * sinf(t);
        scan::Inertial data{up, {56 * cosf(t), 36 * sinf(t), -28}, north * 26 - up * 38};
        if (depth_mode == 1)
          data.field = {125, 0, 0};
        depth.attitude(screen, data, depth_mode != 2, frozen);
      } else if (shown == Page::Inertial) {
        trace = {};
        char gyro[24], mag[24];
        snprintf(gyro, sizeof gyro, "%d -2 5", reading % 30 - 15);
        snprintf(mag, sizeof mag, "14 %d 36", reading % 20 - 10);
        screen.inertial(v.axes, gyro, mag, true, frozen, status);
        if (panel.streaming)
          printf("IMU,%s,%s,%s\n", v.axes, gyro, mag);
      } else if (shown == Page::Overlay) {
        trace = {};
        // A moving 100 mm square at 250 mm against a 1.8 m wall. Ray cast the
        // depth sensor and camera separately so registration errors are visible.
        static scan::Overlay overlay;
        scan::Ranges ranges{};
        float center = 12.0f * (std::abs(reading % 20 - 10) - 5);
        auto target = [center](float x, float y) {
          return fabsf(x - center) < 50 && fabsf(y) < 50;
        };
        for (int i = 0; !depth_mode && i < 64; ++i) {
          float x = tanf((i % 8 - 3.5f) * .09817477f), y = tanf((i / 8 - 3.5f) * .09817477f);
          bool front = target(18 + x * 253.6f, y * 253.6f);
          ranges[i] = front ? 254 : 1804;
        }
        overlay.prepare(ranges, depth_mode == 2 ? "NO TOF" : nullptr);
        screen.camera(
            [=](int u, int v) -> uint16_t {
              float x = (u - 119.5f) * 250 / 230.5f, y = (v - 119.5f) * 250 / 230.5f;
              if (target(x, y)) {
                if (fabsf(x - center) > 46 || fabsf(y) > 46)
                  return 0xff59;
                return (x - center) * (x - center) + y * y < 20 * 20 ? 0x4a08 : 0xc446;
              }
              return u % 30 == 0 || v % 30 == 0 ? 0x4a8c : (u / 30 + v / 30) % 2 ? 0x1927 : 0x2129;
            },
            camera_ok, frozen, scan::Echo::Offline, status, &overlay);
      } else if (shown == Page::Depth) {
        trace = {};

        scan::Ranges ranges{};
        for (int i = 0; i < 64; i++) {
          int x = i % 8, y = i / 8, dx = x - 2 - reading % 4, dy = y - 3;
          ranges[i] =
              dx * dx + dy * dy < 5 ? 630 + 20 * dy + reading % 8 * 40 : 1150 + 80 * x + 14 * y;
        }
        ranges[7] = 0;
        if (depth_mode)
          ranges.fill(0);
        depth.show(screen, ranges, frozen, depth_mode == 2 ? "NO SENSOR" : nullptr, status);
      } else if (shown == Page::Presence || shown == Page::Camera) {
        if ((previous != Page::Presence && previous != Page::Camera) || key == 'z' || key == 'a')
          warm = 2;
        if (key == '.' && warm)
          --warm;
        if (!frozen || !trace.count || shown == Page::Camera)
          trace.push(!radar_ok ? scan::Echo::Offline
                     : warm    ? scan::Echo::Warming
                     : motion  ? scan::Echo::Motion
                               : scan::Echo::Clear);
        if (shown == Page::Presence)
          screen.presence(trace, frozen, "BAT 82%", status);
        else
          screen.camera(
              [this](int x, int y) -> uint16_t {
                // Asymmetric synthetic calibration chart. The target moves with sample time.
                static constexpr uint16_t bars[] = {0xffce, 0x27fa, 0xfc88, 0x6772, 0xad5f, 0xeaf2};
                if (y < 44)
                  return bars[x / 40];
                int dx = x - (38 + (reading * 11) % 164), dy = y - 149;
                int r = dx * dx + dy * dy;
                if (r < 1156)
                  return r < 121 ? 0xffff : r < 529 ? 0x20e6 : 0x06fa;
                if (y >= 208)
                  return (x / 12 % 2) ? 0x7bef : 0x1082;
                if (x % 24 == 0 || y % 24 == 0)
                  return 0x3189;
                return 0x10c4;
              },
              camera_ok, frozen, trace.state, status);
      } else {
        trace = {};
        screen.draw({.reading = v,
                     .battery = "BAT 82%",
                     .voltage = "3.98 V",
                     .status = status,
                     .frozen = frozen,
                     .spectrum = shown == Page::Spectrum,
                     .review = panel.reviewing,
                     .alert = panel.alert});
      }
      assert(screen.lines == 240 && screen.pages == 8);
      if (panel.streaming)
        snprintf(csv, sizeof csv, "SURVEY,%s,%s,%s,%s,%s,BAT 82%%,3.98 V", v.temp, v.humidity,
                 v.light, v.axes, v.rf);
    }
    snprintf(state, sizeof state, "%d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %s", closed,
             int(page), frozen, rf, panel.alert, panel.streaming, volume, scans, panel.reviewing,
             motion, radar_ok, camera_ok, depth_mode, holo,
             !closed && !panel.beaming && !panel.reviewing && !panel.alert && scan::away(page) &&
                 v.frame.acquired(),
             int(panel.beam_time(now)), status);
  }
};
