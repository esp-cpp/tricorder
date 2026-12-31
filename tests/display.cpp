#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <string_view>

#include "../main/interface.hpp"

#if __has_include("render2d_canvas.hpp")
#include "render2d_canvas.hpp"
#endif

namespace {
using namespace scan::display;

struct StatusDisplay : scan::Interface<StatusDisplay> {
  std::array<std::array<uint8_t, kOledWidth>, kOledPages> pages{};
  int received = 0;
  void oled_page(int index, const uint8_t *bytes) {
    assert(index == received && bytes[0] == 0x40);
    ++received;
    std::copy_n(bytes + 1, kOledWidth, pages[index].begin());
  }
};

void check_oled() {
  using espp::render2d::kSmallFont;
  StatusDisplay oled;
  constexpr std::array<std::string_view, 4> lines{"MATCH 100%", "PATTERN LOCK", "",
                                                  "1234567890123456789012"};
  oled.oled(lines[0], lines[1], lines[2], lines[3]);
  assert(oled.received == kOledPages);
  for (int y = 0; y < 64; ++y) {
    const auto text = lines[y / 16];
    const int width = text.size() <= 10 ? 12 : 6;
    for (int x = 0; x < kOledWidth; ++x) {
      const auto index = x / width;
      bool lit = false;
      if (index < static_cast<int>(text.size()) && (index + 1) * width <= kOledWidth) {
        const int row = (text[index] - kSmallFont.first) * 8 + y % 16 / 2;
        lit = kSmallFont.lines[row] & (0x80 >> (x % width * 6 / width));
      }
      assert(lit == bool(oled.pages[y / 8][x] & (1 << (y % 8))));
    }
  }
}

void check_instruments() {
  using namespace espp::render2d;
  static std::array<uint16_t, kWidth * kHeight> image{};
  std::array<uint16_t, 64> zones{};
  for (size_t i = 0; i < zones.size(); ++i)
    zones[i] = static_cast<uint16_t>(0x1000 + i);
  const auto plot = [](int x, int y, int count, uint16_t color) {
    assert(x >= 0 && x + count <= kWidth && y >= 0 && y < kHeight);
    std::fill_n(image.data() + y * kWidth + x, count, color);
  };
  for (int y = 0; y < kHeight; ++y)
    draw_reticle(Raster(Rect{0, y, kWidth, 1}, plot), 0xffff);
  for (int y = 0; y < kHeight; ++y) {
    for (int x = 0; x < kWidth; ++x) {
      const int dx = std::abs(x - 120), dy = std::abs(y - 120);
      const bool mark = (dx < 2 && dy >= 6 && dy <= 17) || (dy < 2 && dx >= 6 && dx <= 17) ||
                        (dx > 82 && dy > 82 && dx <= 98 && dy <= 98 && (dx >= 96 || dy >= 96));
      assert(image[y * kWidth + x] == (mark ? 0xffff : 0));
    }
  }
  const Raster frame(Rect{0, 0, kWidth, kHeight}, plot);
  draw_compass(frame, 90);
  assert(image[20 * kWidth + 209] == 0xfa28);
  draw_depth_map(frame, zones);
  for (int i = 0; i < 64; ++i)
    assert(image[(7 + i / 8 * 4) * kWidth + 205 + i % 8 * 4] == zones[i]);

#if __has_include("render2d_canvas.hpp")
  Renderer renderer({.width = kWidth, .height = kHeight, .strip_height = kStripHeight});
  assert(renderer.is_valid());
  std::array<uint16_t, kWidth * kStripHeight> pixels{};
  for (bool depth : {false, true}) {
    for (int pass = 0; pass < 2; ++pass) {
      renderer.begin();
      const RendererCanvas canvas(renderer);
      draw_reticle(canvas, 0xffff);
      if (depth)
        draw_depth_map(canvas, zones);
      else
        draw_compass(canvas, 90);
      assert(renderer.counts().left_out == 0);
      for (size_t strip = 0; strip < renderer.strips(); ++strip) {
        if (pass == 1) {
          assert(!renderer.has_changed(strip));
          continue;
        }
        const bool rendered = renderer.render(strip, pixels);
        assert(rendered);
        for (size_t i = 0; i < pixels.size(); ++i) {
          const auto index = strip * pixels.size() + i;
          const int x = index % kWidth, y = index / kWidth;
          // Boxes agree exactly. Round outlines may have antialiased edges.
          if (x < 200 || y >= 40 || (depth && x >= 203 && x < 235 && y >= 5 && y < 37))
            assert(pixels[i] == image[index]);
          if (!depth && x == 209 && y == 20)
            assert((pixels[i] >> 11) > 20);
        }
      }
    }
  }
#endif
}
} // namespace

int main() {
  check_oled();
  check_instruments();
}
