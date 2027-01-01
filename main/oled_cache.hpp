/// @file oled_cache.hpp
/// @brief Write SSD1306 pages only when their contents change.
#pragma once

#include <array>
#include <cstdint>
#include <cstring>

namespace scan {
/// @brief Remember the last successfully sent contents of each SSD1306 page.
///
/// SSD1306 horizontal addressing. Every dirty page sets its own window so
/// skipping pages or retrying a failed transfer cannot shift the next row.
class OledCache {
  std::array<std::array<uint8_t, 128>, 8> last_{};
  std::array<bool, 8> valid_{};

public:
  /// @brief Force all eight pages to be sent after initialization or wake.
  void invalidate() { valid_.fill(false); }

  /// @brief Send a page with its address window. A failed write leaves the page dirty.
  template <typename Write> bool send(int index, const uint8_t *page, Write &&write) {
    if (index < 0 || index >= 8 || !page || page[0] != 0x40)
      return false;
    auto &saved = last_[index];
    if (valid_[index] && !std::memcmp(saved.data(), page + 1, saved.size()))
      return true;
    valid_[index] = false;
    auto p = static_cast<uint8_t>(index);
    const uint8_t window[] = {0, 0x21, 0, 127, 0x22, p, p};
    if (!write(window, sizeof window) || !write(page, saved.size() + 1))
      return false;
    std::memcpy(saved.data(), page + 1, saved.size());
    valid_[index] = true;
    return true;
  }
};
} // namespace scan
