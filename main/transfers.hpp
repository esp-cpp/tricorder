#pragma once
#include "dirty_regions.hpp"
#include <algorithm>
#include <cassert>

namespace scan {
// One persistent history per physical TFT. All producers supply complete frames in
// order, already in wire byte order. take() compacts the strip in place.
class Transfers {
  static constexpr int rows = 8;
  espp::DirtyRegions dirty{{.width = 240, .height = 240, .strip_height = rows, .region_cost = 320}};
  alignas(16) uint16_t pixels[240 * rows]{};

public:
  void invalidate() { dirty.forget(); }
  template <class Send> void line(int y, const uint16_t *src, Send send) {
    assert(y >= 0 && y < 240);
    std::copy_n(src, 240, pixels + (y % rows) * 240);
    if (y % rows == rows - 1)
      for (auto r : dirty.take(y / rows, pixels))
        send(r);
  }
};
} // namespace scan
