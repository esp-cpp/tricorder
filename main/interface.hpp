/// @file interface.hpp
/// @brief Draw the field, radio, inertial, radar and camera pages and OLED status.
#pragma once

#include <algorithm>
#include <array>
#include <cstdint>
#include <string_view>

#include "display.hpp"
#include "door.hpp"
#include "optics.hpp"
#include "registration.hpp"

namespace scan {
/// @brief Values borrowed for one Field or Spectrum frame.
struct FieldView {
  const survey::Reading &reading; ///< Live or recalled sensor values.
  const char *battery = "";       ///< Charge text including low battery warnings.
  const char *voltage = "";       ///< Formatted cell voltage.
  const char *status = "";        ///< Record bank and most recent action.
  bool frozen = false;            ///< Show the HOLD indicator.
  bool spectrum = false;          ///< Show radio and battery instead of environmental data.
  bool review = false;            ///< Viewing a saved record.
  bool alert = false;             ///< Override the title with the alert state.
};

/// @brief Draw TFT rows and SSD1306 pages on a physical or emulated instrument.
/// @tparam Output Derived type with synchronous window(), line() and oled_page() methods.
template <typename Output> class Interface {
  Output &out() { return static_cast<Output &>(*this); }

  void band(int y, int height, uint16_t color, std::string_view text, int scale = 3) {
    using namespace espp::render2d;
    out().window(y, height);
    const widgets::Label label{.at = {17, (height - 7 * scale) / 2}, .scale = scale};
    std::array<uint16_t, display::kWidth> pixels;
    for (int row = 0; row < height; ++row) {
      pixels.fill(display::kBackground);
      const Raster canvas(Rect{0, row, display::kWidth, 1},
                          [&pixels](int x, int, int count, uint16_t value) {
                            std::fill_n(pixels.data() + x, count, value);
                          });
      canvas.fill({0, 0, 10, height - 3}, color);
      label.draw(canvas, text, color);
      out().line(y + row, pixels.data());
    }
  }

public:
  /// @brief Send a title, fault message or footer around the 3D viewport.
  void depth_label(int y, int h, uint16_t ink, const char *text) { band(y, h, ink, text, 2); }

  /// @brief Show raw body-frame acceleration, angular velocity and magnetic field.
  void inertial(const char *accel, const char *gyro, const char *mag, bool valid, bool hold,
                const char *status) {
    band(0, 36, 0xfcb1, hold ? "IMU HOLD" : "IMU / XYZ", 3);
    band(36, 26, 0x97ff, "ACCEL / MG", 2);
    band(62, 42, 0xff2a, accel, 2);
    band(104, 26, 0x97ff, "GYRO / DPS", 2);
    band(130, 42, 0xfd08, valid ? gyro : "-- -- --", 2);
    band(172, 26, 0x97ff, "MAG / UT", 2);
    band(198, 42, 0xc51f, valid ? mag : "-- -- --", 2);
    oled(valid ? "9 AXIS" : "NO 9 AXIS", hold ? "HOLD" : "XYZ", status, "RAW FIELD");
  }

  /// @brief Draw one environmental or radio reading with its OLED status.
  /// @param view Values valid for the duration of this call.
  void draw(const FieldView &view) {
    const auto &reading = view.reading;
    band(0, 36, 0xfcb1,
         view.alert      ? "ALERT"
         : view.review   ? "RECALL"
         : view.frozen   ? "DATA HOLD"
         : view.spectrum ? "SPECTRUM"
                         : "FIELD / 07");
    band(36, 54, 0xff2a, view.spectrum ? reading.rf : reading.temp, 4);
    band(90, 44, 0x97ff, view.spectrum ? view.voltage : reading.humidity);
    band(134, 52, 0xc51f, view.spectrum ? view.battery : reading.light);
    band(186, 54, 0xfd08, reading.axes, 2);
    oled(view.battery, view.voltage, view.status, reading.rf);
  }

  /// @brief Plot presence events with the newest sample at the right. Bar height is binary.
  void presence(const Trace &trace, bool hold, const char *battery, const char *status) {
    band(0, 36, 0xfcb1, hold ? "RADAR HOLD" : "PRESENCE", 3);
    uint16_t color = trace.state == Echo::Motion ? 0xfb26 : 0x97ff;
    band(36, 66, color, echo_text(trace.state), 4);
    out().window(102, 88);
    for (int y = 0; y < 88; ++y) {
      uint16_t row[240];
      for (int x = 0; x < 240; ++x) {
        int age = 29 - x / 8;
        bool known = age < trace.count;
        int bar = ((trace.bits >> age) & 1) ? 60 : 6;
        bool ink = known && x % 8 < 6 && y < 74 && y >= 74 - bar;
        row[x] = ink ? (bar > 6 ? 0xfb26 : 0x97ff)
                     : (y == 75 || y == 12 ? 0x39c9 : display::kBackground);
      }
      out().line(102 + y, row);
    }
    band(190, 50, 0xc51f, "EVENT HISTORY", 2);
    oled(battery, hold ? "RADAR HOLD" : "5.8 GHZ", status, echo_text(trace.state));
  }

  /// @brief Compose a native RGB565 camera frame, targeting marks and optional depth overlay.
  /// @param pixel Return a camera sample at TFT coordinates (x, y).
  /// @param valid Whether a frame is available.
  /// @param hold Show the frozen-frame indicator.
  /// @param echo Radar state used for the reticle color.
  /// @param status Status text for the third OLED line.
  /// @param overlay Optional calibrated ToF marks for this frame.
  template <typename Pixel>
  void camera(Pixel &&pixel, bool valid, bool hold, Echo echo, const char *status,
              const Overlay *overlay = nullptr) {
    if (valid) {
      out().window(0, 240);
      for (int y = 0; y < 240; ++y) {
        uint16_t row[240];
        for (int x = 0; x < display::kWidth; ++x)
          row[x] = pixel(x, y);
        const espp::render2d::Raster canvas(
            espp::render2d::Rect{0, y, display::kWidth, 1},
            [&row](int x, int, int count, uint16_t color) { std::fill_n(row + x, count, color); });
        display::draw_reticle(canvas, echo == Echo::Motion ? 0xfd08 : 0xffff);
        if (overlay)
          overlay->line(y, row);
        out().line(y, row);
      }
    } else {
      band(0, 52, 0xfcb1, "CAMERA", 3);
      band(52, 132, 0xff2a, "NO FRAME", 4);
      band(184, 56, 0x97ff, "CHECK FLEX", 3);
    }
    oled(overlay ? "CAM + TOF" : "CAMERA",
         !valid ? "NO FRAME"
         : hold ? "HOLD"
                : "LIVE",
         status, overlay ? (valid ? overlay->summary : "-- MM") : echo_text(echo));
  }

  /// @brief Draw four status lines using the same small font as the TFT.
  ///
  /// The SSD1306 takes vertical groups of eight bits, low bit first. Double each
  /// glyph row vertically and double columns only when the whole line fits.
  void oled(std::string_view first, std::string_view second, std::string_view third,
            std::string_view fourth) {
    using namespace espp::render2d;
    int index = 0;
    for (const auto text : {first, second, third, fourth}) {
      const int scale = text.size() <= display::kOledWidth / (2 * kSmallFont.width) ? 2 : 1;
      const int columns = display::kOledWidth / (scale * kSmallFont.width);
      for (int half = 0; half < 2; ++half) {
        std::array<uint8_t, display::kOledWidth + 1> page{0x40};
        const Raster canvas(Rect{0, half * 4, display::kOledWidth / scale, 4},
                            [&page, scale](int x, int y, int count, uint16_t) {
                              const auto bits = static_cast<uint8_t>(3u << (2 * (y % 4)));
                              for (int i = x * scale; i < (x + count) * scale; ++i)
                                page[1 + i] |= bits;
                            });
        canvas.text(0, 0, text.substr(0, columns), 1);
        out().oled_page(index++, page.data());
      }
    }
  }
};
} // namespace scan
