/// @file head.hpp
/// @brief Coordinate camera, radar and ranging hardware on the survey task.
#pragma once

#include <chrono>

#include "at581x.hpp"
#include "esp_camera.h"
#include "esp_heap_caps.h"
#include "i2c.hpp"
#include "img_converters.h"
#include "vl53l5cx.hpp"

#include "depth.hpp"
#include "optics.hpp"
#include "registration.hpp"
#include "survey_scan.hpp"

namespace scan {
/// @brief Own the forward sensors. Call from the survey task with the shared bus available.
class Head {
  using Clock = std::chrono::steady_clock;
  espp::I2c &bus;
  espp::At581x radar;
  bool active = false, ready = false, attempted = false, streaming = false, valid = false;
  Clock::time_point settle{};
  uint16_t *pixels = nullptr;

  using ToF = espp::Vl53l5cx;
  ToF tof;
  ToF::RangingData ranging_data_{};
  DepthView depth;
  Overlay overlay;
  static constexpr Registration calibration{}; // Replace with tools/calibrate.py output.
  Ranges ranges{};
  bool fresh = false;
  bool configured = false, ranging = false, tried = false, received = false;
  Clock::time_point deadline{};

  void stop_depth() {
    std::error_code ec;
    if (ranging && (!tof.stop_ranging(ec) || !tof.set_power_mode(ToF::PowerMode::SLEEP, ec)))
      configured = false;
    ranging = tried = received = false;
    ranges.fill(0);
  }

  template <typename Screen>
  void measure_depth(Screen &screen, bool hold, const char *status, bool fused = false,
                     bool data_only = false) {
    fresh = false;
    std::error_code ec;
    if (!tried) {
      tried = true;
      if (!configured) {
        if (!data_only)
          depth.show(screen, ranges, hold, "LOADING", status);
        configured = tof.initialize(ec) && tof.set_resolution(ToF::Resolution::ZONES_8X8, ec) &&
                     tof.set_ranging_frequency_hz(4, ec);
      }
      ranging =
          configured && tof.set_power_mode(ToF::PowerMode::WAKEUP, ec) && tof.start_ranging(ec);
      if (!ranging)
        configured = false;
      deadline = Clock::now() + std::chrono::seconds(2);
    }
    if (ranging && (!hold || !received)) {
      if (tof.is_data_ready(ec) && tof.get_ranging_data(ranging_data_, ec)) {
        for (size_t i = 0; i < 64; ++i)
          ranges[i] = ranging_data_.is_valid(i) && ranging_data_.distance_mm[i] > 0
                          ? ranging_data_.distance_mm[i]
                          : 0;
        fresh = received = true;
        deadline = Clock::now() + std::chrono::seconds(2);
      } else if (ec || Clock::now() > deadline) {
        stop_depth();
        tried = true;
        configured = false;
      }
    } else if (hold && received) {
      deadline = Clock::now() + std::chrono::seconds(2);
    }
    if (data_only)
      return;
    if (fused) {
      overlay.prepare(ranges, !ranging ? "NO TOF" : !received ? "WAITING" : nullptr, calibration);
      return;
    }
    depth.show(screen, ranges, hold,
               !ranging    ? "NO SENSOR"
               : !received ? "WAITING"
                           : nullptr,
               status);
  }

  void stop_camera() {
    if (streaming)
      esp_camera_deinit();
    streaming = attempted = valid = false;
    heap_caps_free(pixels);
    pixels = nullptr;
  }

  void capture(bool hold) {
    if (hold && valid)
      return;
    if (!attempted) {
      attempted = true;
      pixels = static_cast<uint16_t *>(
          heap_caps_malloc(240 * 240 * 2, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT));
      if (!pixels)
        return;
      camera_config_t c{};
      c.pin_pwdn = c.pin_reset = -1;
      c.pin_xclk = 10;
      c.pin_pclk = 13;
      c.pin_href = 47;
      c.pin_vsync = 38;
      c.pin_sccb_sda = 40;
      c.pin_sccb_scl = 39;
      c.pin_d0 = 15;
      c.pin_d1 = 17;
      c.pin_d2 = 18;
      c.pin_d3 = 16;
      c.pin_d4 = 14;
      c.pin_d5 = 12;
      c.pin_d6 = 11;
      c.pin_d7 = 48;
      c.xclk_freq_hz = 20000000;
      c.pixel_format = PIXFORMAT_JPEG;
      c.frame_size = FRAMESIZE_240X240;
      c.jpeg_quality = 13;
      c.fb_count = 2;
      c.fb_location = CAMERA_FB_IN_PSRAM;
      c.grab_mode = CAMERA_GRAB_LATEST;
      streaming = esp_camera_init(&c) == ESP_OK;
    }
    if (!streaming)
      return;
    auto *frame = esp_camera_fb_get();
    valid = frame && frame->format == PIXFORMAT_JPEG && frame->width == 240 &&
            frame->height == 240 &&
            jpg2rgb565_bounded(frame->buf, frame->len, reinterpret_cast<uint8_t *>(pixels),
                               240 * 240 * 2, JPEG_IMAGE_SCALE_0);
    if (frame)
      esp_camera_fb_return(frame);
  }

  void poll_radar(bool sample) {
    if (!active) {
      active = true;
      std::error_code ec;
      uint8_t release = 0xff;
      ready =
          bus.write(0x22, &release, 1) && radar.initialize(ec) && radar.set_rf_enabled(true, ec);
      settle = Clock::now() + std::chrono::milliseconds(2100);
    }
    if (sample || !trace.count) {
      uint8_t ports = 0;
      trace.push(!ready || !bus.read(0x22, &ports, 1) ? Echo::Offline
                 : Clock::now() < settle              ? Echo::Warming
                 : (ports & 1)                        ? Echo::Motion
                                                      : Echo::Clear);
    }
  }

public:
  /// @brief Sample only the devices needed by the active Science page.
  template <typename Screen>
  void sample_scan(Screen &screen, ScanFrame &f, int rate, bool radio, int dbm, unsigned survey) {
    if (f.holo || f.page == Page::Subspace) {
      if (active || attempted || tried)
        stop();
      if (!f.holo && (!f.tick || f.radio != radio || f.survey != survey)) {
        f.signal(radio, dbm);
        f.survey = survey;
      }
      return;
    }
    if (active && f.page != Page::Life)
      stop();
    if (attempted && f.page != Page::Transport)
      stop_camera();
    if (f.page == Page::Life) {
      poll_radar(true);
      f.echo = trace.state;
    }
    measure_depth(screen, false, "", false, true);
    if (f.page == Page::Transport) {
      capture(false);
      f.preview(valid, rate, [this](int x, int y) { return pixels[y * 240 + x]; });
    }
    f.measure(ranges, ranging, fresh, calibration);
  }

  /// @brief Borrow a camera frame until the next capture or stop. Null means unavailable.
  ///
  /// Borrowed only during the synchronous row transfers on the survey task.
  const uint16_t *viewfinder() const { return valid ? pixels : nullptr; }

  /// @brief Capture and borrow a fresh image for the transport animation.
  const uint16_t *refresh_viewfinder() {
    capture(false);
    return viewfinder();
  }

  /// @brief Extend the ranging deadline while the displayed record is held.
  void pause_scan() {
    if (ranging)
      deadline = Clock::now() + std::chrono::seconds(2);
  }
  Trace trace;

  /// @brief Borrow the shared 3D workspace for an attitude or depth frame.
  DepthView &graphics() { return depth; }

  /// @brief Write the raw sensor grid in row order for calibration.
  void log_depth() const {
    if (!received)
      return;
    printf("TOF");
    for (auto mm : ranges)
      printf(",%u", unsigned(mm));
    printf("\n");
  }
  explicit Head(espp::I2c &b)
      : bus(b)
      , radar({.write = [&b](uint8_t address, const uint8_t *data,
                             size_t size) { return b.write(address, data, size); },
               .read_register =
                   [&b](uint8_t address, uint8_t reg, uint8_t *data, size_t size) {
                     return b.read_at_register(address, reg, data, size);
                   },
               .auto_init = false})
      , tof({.write = [&b](uint8_t a, const uint8_t *p, size_t n) { return b.write(a, p, n); },
             .read = [&b](uint8_t a, uint8_t *p, size_t n) { return b.read(a, p, n); },
             .auto_init = false}) {}

  /// @brief Stop active sensors before sleep or a page transition.
  void stop() {
    stop_depth();
    stop_camera();
    std::error_code ec;
    radar.set_rf_enabled(false, ec);
    active = ready = false;
    trace = {};
  }

  /// @brief Refresh a camera, presence or depth page.
  template <typename Screen>
  void update(Screen &screen, Page page, bool hold, const char *battery, const char *status) {
    if (page == Page::Overlay) {
      if (active)
        stop();
      measure_depth(screen, hold, status, true);
      capture(hold);
      screen.camera([this](int x, int y) { return pixels[y * 240 + x]; }, valid, hold,
                    Echo::Offline, status, &overlay);
      return;
    }
    if (page != Page::Camera && attempted)
      stop_camera();
    if (page != Page::Depth && tried)
      stop_depth();
    if (page != Page::Camera && page != Page::Presence) {
      if (active)
        stop();
      if (page == Page::Depth)
        measure_depth(screen, hold, status);
      return;
    }
    poll_radar(!hold || page == Page::Camera);
    if (page == Page::Camera) {
      capture(hold);
      screen.camera([this](int x, int y) { return pixels[y * 240 + x]; }, valid, hold, trace.state,
                    status);
    } else
      screen.presence(trace, hold, battery, status);
  }
};
} // namespace scan
