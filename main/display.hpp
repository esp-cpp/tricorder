/// @file display.hpp
/// @brief Draw shared RGB565 instruments on an espp render2d canvas.
#pragma once

#include <cstdint>
#include <initializer_list>
#include <span>

#include "render2d_instruments.hpp"

namespace scan {
/// Shared display geometry and RGB565 artwork for hardware and simulators.
namespace display {
inline constexpr int kWidth = 240;              ///< TFT width in pixels.
inline constexpr int kHeight = 240;             ///< TFT height in pixels.
inline constexpr int kStripHeight = 8;          ///< Rows compared together for TFT transfers.
inline constexpr int kOledWidth = 128;          ///< Pixels per SSD1306 page.
inline constexpr int kOledPages = 8;            ///< Eight rows per page.
inline constexpr uint16_t kBackground = 0x0843; ///< Native RGB565 background.

/// @brief Draw the targeting marks in camera coordinates before depth annotations.
/// @param canvas Full frame or a clipped view of the current scanline.
/// @param color RGB565 accent for the radar state.
inline void draw_reticle(const espp::render2d::Canvas auto &canvas, uint16_t color) {
  constexpr espp::render2d::instruments::Target corners{
      .center = {120, 120}, .radius = 98, .arm = 16, .width = 3};
  corners.draw(canvas, color);
  for (int start : {103, 126}) {
    canvas.fill({start, 119, 12, 3}, color);
    canvas.fill({119, start, 3, 12}, color);
  }
}

/// @brief Draw the compass in the upper right of the 3D viewport.
/// @param canvas Native RGB565 surface with its origin below the title.
/// @param heading_deg Magnetic heading in degrees clockwise from north.
inline void draw_compass(const espp::render2d::Canvas auto &canvas, int heading_deg) {
  constexpr espp::render2d::instruments::Compass compass{.center = {219, 20}, .radius = 15};
  constexpr espp::render2d::widgets::Theme theme{.muted = 0x5557, .highlight = 0xfa28};
  compass.draw(canvas, heading_deg * (espp::render2d::kTau / 360.f), theme);
}

/// @brief Draw one cell per ToF zone over the 3D viewport.
/// @param canvas Surface in the same coordinates as draw_compass().
/// @param colors Row-major native RGB565 values. Zero denotes a missing return.
inline void draw_depth_map(const espp::render2d::Canvas auto &canvas,
                           std::span<const uint16_t, 64> colors) {
  constexpr espp::render2d::widgets::Panel frame{
      .bounds = {200, 2, 38, 38}, .radius = 3, .border = 1};
  constexpr espp::render2d::instruments::Heatmap map{.bounds = {203, 5, 32, 32}};
  frame.draw(canvas, 0x5557);
  map.draw(canvas, colors);
}
} // namespace display
} // namespace scan
