/// @file transfers.hpp
/// @brief Compare complete TFT strips and forward changed regions.
#pragma once

#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>

#include "dirty_regions.hpp"
#include "display.hpp"

namespace scan {
/// @brief Track changed TFT rectangles across all pages of one physical display.
///
/// Submit complete frames in row order, including any camera pixels and overlays.
/// DirtyRegions compacts each strip in place. The region pixels are borrowed only
/// for the duration of the synchronous send callback.
class Transfers {
public:
  /// @brief Byte order expected by the destination.
  enum class Order { Native, Spi };

  /// @brief Choose once per sink. Only changed pixels are swapped for the SPI panel.
  explicit Transfers(Order order = Order::Native)
      : dirty_({.width = display::kWidth,
                .height = display::kHeight,
                .strip_height = display::kStripHeight,
                .region_cost = 320,
                .swap_bytes = order == Order::Spi}) {}

  /// @brief Force a full refresh on the next frame, for example after wake.
  void invalidate() { dirty_.forget(); }

  /// @brief Append a row and send any changed regions at the end of the strip.
  /// @param y Absolute TFT row, starting at zero.
  /// @param src One complete row in native RGB565 order.
  /// @param send Synchronous consumer of an espp::DirtyRegions::Region.
  template <typename Send> void line(int y, const uint16_t *src, Send &&send) {
    using namespace display;
    assert(y >= 0 && y < kHeight);
    std::copy_n(src, kWidth, pixels_.data() + (y % kStripHeight) * kWidth);
    if (y % kStripHeight != kStripHeight - 1)
      return;
    for (const auto &region : dirty_.take(y / kStripHeight, pixels_))
      send(region);
  }

private:
  static_assert(display::kHeight % display::kStripHeight == 0);
  espp::DirtyRegions dirty_;
  alignas(16) std::array<uint16_t, display::kWidth * display::kStripHeight> pixels_{};
};
} // namespace scan
