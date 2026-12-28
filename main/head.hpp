#pragma once
#include "at581x.hpp"
#include "esp_camera.h"
#include "esp_heap_caps.h"
#include "i2c.hpp"
#include "img_converters.h"
#include "optics.hpp"
#include <chrono>

namespace scan {
class Head {
  using Clock = std::chrono::steady_clock;
  espp::I2c &bus;
  espp::At581x radar;
  bool active = false, ready = false, attempted = false, streaming = false, valid = false;
  Clock::time_point settle{};
  uint16_t *pixels = nullptr;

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

public:
  Trace trace;
  explicit Head(espp::I2c &b)
      : bus(b)
      , radar({.write = [&b](uint8_t address, const uint8_t *data,
                             size_t size) { return b.write(address, data, size); },
               .read_register =
                   [&b](uint8_t address, uint8_t reg, uint8_t *data, size_t size) {
                     return b.read_at_register(address, reg, data, size);
                   },
               .auto_init = false}) {}
  void stop() {
    stop_camera();
    std::error_code ec;
    radar.set_rf_enabled(false, ec);
    active = ready = false;
    trace = {};
  }
  template <class Screen>
  void update(Screen &screen, Page page, bool hold, const char *battery, const char *status) {
    if (page != Page::Camera && page != Page::Presence) {
      if (active)
        stop();
      return;
    }
    if (!active) {
      active = true;
      std::error_code ec;
      uint8_t release = 0xff;
      ready =
          bus.write(0x22, &release, 1) && radar.initialize(ec) && radar.set_rf_enabled(true, ec);
      settle = Clock::now() + std::chrono::milliseconds(2100);
    }
    if (page != Page::Camera && attempted)
      stop_camera();
    if (!hold || !trace.count || page == Page::Camera) {
      uint8_t ports = 0;
      trace.push(!ready || !bus.read(0x22, &ports, 1) ? Echo::Offline
                 : Clock::now() < settle              ? Echo::Warming
                 : (ports & 1)                        ? Echo::Motion
                                                      : Echo::Clear);
    }
    if (page == Page::Camera) {
      capture(hold);
      screen.camera([this](int x, int y) { return pixels[y * 240 + x]; }, valid, hold, trace.state,
                    status);
    } else
      screen.presence(trace, hold, battery, status);
  }
};
} // namespace scan
