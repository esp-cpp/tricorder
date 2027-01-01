#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <string_view>

#include "../main/interface.hpp"
#include "../main/navigation.hpp"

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

void check_fonts() {
  using namespace scan::antonio;
  const auto &panel = scan::kNavigation.config().font;
  assert(panel.lines.data() == kFont16.lines.data());
  // Check all the baked data, including glyphs not exercised by a typical sample.
  for (const auto *font : {&kFont16, &kFont24, &kFont32, &kDigits48}) {
    assert(font->is_valid());
    assert(std::is_sorted(font->more.begin(), font->more.end()));
    const auto contiguous = font->glyphs.size() - font->more.size();
    size_t offset = 0;
    for (size_t i = 0; i < font->glyphs.size(); ++i) {
      const auto code = i < contiguous ? U' ' + static_cast<char32_t>(i)
                                       : static_cast<char32_t>(font->more[i - contiguous]);
      const auto glyph = font->letter(code);
      assert(font->glyphs[i].start == offset);
      assert(glyph.lines == font->lines.data() + offset);
      assert(glyph.advance > 0 && glyph.top >= 0 && glyph.top + glyph.height <= font->height);
      offset += static_cast<size_t>(glyph.stride * glyph.height);
      assert(offset <= font->lines.size());
      bool visible = false;
      for (int y = 0; y < glyph.height; ++y) {
        for (int x = 0; x < glyph.width; ++x) {
          if (glyph.at(x, y) == 0)
            continue;
          assert(x + glyph.left >= 0 && x + glyph.left < glyph.advance);
          visible = true;
        }
      }
      assert(visible == (code != U' '));
    }
    assert(offset == font->lines.size());
    if (font != &kDigits48)
      assert(font->letter(U'µ').height > 0);
    assert(font->letter(U'°').height > 0);
  }

  // Verify the longest survey titles even with the wider HOLD tag present.
  const auto layout = scan::kNavigation.layout();
  const auto tag = std::max(35, 11 + static_cast<int>(panel.size_of("HOLD").x()));
  for (const auto &page : scan::kPages)
    assert(panel.size_of(page.title).x() + 8 <= layout.title.width - 44 - tag);
  auto screen = scan::make_screen();
  assert(screen.select(scan::Page::Transport));
  assert(panel.size_of("ACPT").x() + 8 <= screen.layout().action.width);
  assert(panel.size_of("PATTERN LOCK").x() + 8 <= screen.layout().message.width);
}

void check_oled() {
  using namespace espp::render2d;
  StatusDisplay oled;
  constexpr std::array<std::string_view, 4> lines{"MATCH 100%", "PATTERN LOCK", "",
                                                  "1234567890123456789012"};
  oled.oled(lines[0], lines[1], lines[2], lines[3]);
  assert(oled.received == kOledPages);
  assert(scan::antonio::kFont16.size_of(lines[1]).x() <= kOledWidth);
  assert(scan::antonio::kFont16.size_of(lines[3]).x() > kOledWidth);
  // Compare every bit to the glyphs, independently of Raster and SSD1306 packing.
  for (int i = 0; i < 4; ++i) {
    const bool compact = i == 3;
    const auto text = compact ? std::string_view("1234567890123456789..") : lines[i];
    const auto &font = compact ? kSmallFont : scan::antonio::kFont16;
    std::array<std::array<bool, kOledWidth>, 16> expected{};
    int pen = 0;
    for (const char c : text) {
      const auto glyph = font.letter(c);
      for (int y = 0; y < 16; ++y) {
        const int dy = (compact ? y / 2 : y) - glyph.top;
        if (dy < 0 || dy >= glyph.height)
          continue;
        for (int dx = 0; dx < glyph.width; ++dx) {
          const int x = pen + glyph.left + dx;
          if (x >= 0 && x < kOledWidth && glyph.at(dx, dy) >= (1 << (glyph.bits - 1)))
            expected[y][x] = true;
        }
      }
      pen += glyph.advance;
    }
    for (int y = 0; y < 16; ++y)
      for (int x = 0; x < kOledWidth; ++x)
        assert(expected[y][x] == bool(oled.pages[2 * i + y / 8][x] & (1 << (y % 8))));
  }
}

void check_readout() {
  using namespace espp::render2d;
  constexpr uint16_t ink = 0xffff;
  const auto image = [](std::string_view text, int height) {
    std::array<std::array<uint16_t, kWidth>, 54> rows{};
    const Readout readout(text, height);
    for (int row = 0; row < height; ++row) {
      rows[row].fill(kBackground);
      readout.draw(row, rows[row], ink);
      assert(rows[row].front() == kBackground && rows[row].back() == kBackground);
    }
    return rows;
  };
  const auto temperature = image("22.1 C", 54);
  const auto digit = scan::antonio::kDigits48.letter('2');
  bool edge = false;
  for (int y = 0; y < digit.height; ++y) {
    for (int x = 0; x < digit.width; ++x) {
      const auto color = temperature[3 + digit.top + y][17 + digit.left + x];
      assert(color == mix(kBackground, ink, digit.at(x, y), (1 << digit.bits) - 1));
      edge |= color != ink && color != kBackground;
    }
  }
  assert(edge);
  assert(temperature == image("22.1 °C", 54));
  assert(image("-127 DBM", 54) == image("-127 dBm", 54));
  assert(image("MAG / µT", 26) != image("MAG /  T", 26));
  assert(image("P -90°  R -180°", 30) != image("P -90  R -180 ", 30));
  assert(image("-32768 -32768 -32768", 42) != image("-32768 -32768 -32767", 42));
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
  check_fonts();
  check_oled();
  check_readout();
  check_instruments();
}
