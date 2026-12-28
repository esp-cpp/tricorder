#pragma once
#include <array>
#include <cstdint>
#include <cstring>

namespace scan {
// SSD1306 horizontal addressing. Every dirty page sets its own window so
// skipping pages or retrying a failed transfer cannot shift the next row.
class OledCache {
  std::array<std::array<uint8_t, 128>, 8> last{};
  std::array<bool, 8> valid{};

public:
  void invalidate() { valid.fill(false); }
  template <class Write> bool send(int index, const uint8_t *page, Write write) {
    if (index < 0 || index >= 8 || !page || page[0] != 0x40)
      return false;
    auto &saved = last[index];
    if (valid[index] && !std::memcmp(saved.data(), page + 1, saved.size()))
      return true;
    valid[index] = false;
    auto p = static_cast<uint8_t>(index);
    const uint8_t window[] = {0, 0x21, 0, 127, 0x22, p, p};
    if (!write(window, sizeof window) || !write(page, saved.size() + 1))
      return false;
    std::memcpy(saved.data(), page + 1, saved.size());
    valid[index] = true;
    return true;
  }
};
} // namespace scan
