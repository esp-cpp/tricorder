/// @file typography.hpp
/// @brief Fit and draw proportional render2d text on the tricorder's RGB565 readout bands.
#pragma once

#include <algorithm>
#include <array>
#include <string_view>

#include "antonio.hpp"
#include "display.hpp"

namespace scan::display {
/// @brief A single readout, optionally split into large digits and a smaller unit.
/// The strings are borrowed until the last row is sent. No extra image or glyph cache is needed.
class Readout {
public:
  /// @brief Choose a font once per band. Keep sensor logs separate from display-only units.
  Readout(std::string_view text, int height)
      : text_(text)
      , height_(height) {
    using namespace espp::render2d;
    const auto split = text.find(' ');
    if (height >= antonio::kDigits48.height && split != std::string_view::npos && split > 0) {
      const auto number = text.substr(0, split);
      auto unit = text.substr(split + 1);
      if (unit == "C")
        unit = "°C";
      else if (unit == "DBM")
        unit = "dBm";
      const int x = kLeft + static_cast<int>(antonio::kDigits48.size_of(number).x()) + 8;
      if ((unit == "°C" || unit == "dBm" || unit == "LX") &&
          number.find_first_not_of("0123456789+-.") == std::string_view::npos &&
          number.find_first_of("0123456789") != std::string_view::npos &&
          x + antonio::kFont24.size_of(unit).x() <= kRight) {
        font_ = &antonio::kDigits48;
        text_ = number;
        unit_ = unit;
        unit_x_ = x;
        return;
      }
    }
    for (const auto *face :
         {&antonio::kFont32, &antonio::kFont24, &antonio::kFont16, &kSmallFont}) {
      if (face->height <= height && face->size_of(text).x() <= kRight - kLeft) {
        font_ = face;
        return;
      }
    }
    text_ = "OVERFLOW";
  }

  /// @brief Blend the glyph coverage into the current row before dirty-region comparison.
  void draw(int row, std::array<uint16_t, kWidth> &pixels, uint16_t ink) const {
    draw_run(pixels, row, kLeft, (height_ - font_->height) / 2, *font_, text_, ink);
    if (!unit_.empty())
      draw_run(pixels, row, unit_x_,
               (height_ - antonio::kDigits48.height) / 2 + antonio::kDigits48Baseline -
                   antonio::kFont24Baseline,
               antonio::kFont24, unit_, ink);
  }

private:
  static constexpr int kLeft = 17, kRight = kWidth - 4;
  static void draw_run(std::array<uint16_t, kWidth> &pixels, int row, int x, int top,
                       const espp::render2d::Font &font, std::string_view text, uint16_t ink) {
    if (row < top || row >= top + font.height)
      return;
    font.each_letter(text, x, top, 1, {0, row, kWidth, 1}, [&](char32_t code, int column, int y) {
      const auto glyph = font.letter(code);
      const int dy = row - y - glyph.top;
      const int left = column + glyph.left;
      if (dy >= 0 && dy < glyph.height) {
        glyph.each_run(
            dy, std::max(0, -left), std::min(glyph.width, kWidth - left),
            [](int coverage) { return coverage; },
            [&](int start, int count, int coverage) {
              const auto color =
                  espp::render2d::mix(kBackground, ink, coverage, (1 << glyph.bits) - 1);
              std::fill_n(pixels.data() + left + start, count, color);
            });
      }
      return glyph.advance;
    });
  }

  std::string_view text_, unit_;
  int height_, unit_x_{};
  const espp::render2d::Font *font_ = &antonio::kFont16;
};
} // namespace scan::display
