// Exercise the actual wire path, including the destructive strip compaction.
// Build with ESPP render2d and dirty_regions, no display or camera required.
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <cstring>

#include "../main/scan_display.hpp"
#include "../main/transfers.hpp"

struct Display {
  scan::Transfers bus{scan::Transfers::Order::Spi};
  uint16_t reference[240 * 240]{}, panel[240 * 240]{};
  int pixels = 0, windows = 0;
  void window(int y, int h) { assert(y == 0 && h == 240); }
  void oled(const char *, const char *, const char *, const char *) {}
  void line(int y, const uint16_t *row) {
    // Independent reference for a panel that consumes the high byte first.
    std::transform(row, row + 240, reference + y * 240,
                   [](uint16_t p) { return static_cast<uint16_t>((p >> 8) | (p << 8)); });
    bus.line(y, row, [&](auto r) {
      pixels += r.count();
      ++windows;
      for (int j = 0; j < r.height; ++j)
        std::copy_n(r.pixels + j * r.width, r.width, panel + (r.y + j) * 240 + r.x);
    });
    if (y == 239 && memcmp(panel, reference, sizeof panel))
      std::abort();
  }
};
int main() {
  static Display out;
  static scan::ScanDisplay lcd;
  using scan::Page;
  auto selected = Page::Field;
  for (auto &entry : scan::kPages) {
    assert(selected == entry.id);
    selected = scan::next(selected);
  }
  assert(selected == Page::Field);

  scan::ScanFrame lock;
  lock.page = Page::Transport;
  lock.holo = true;
  lock.tick = 67;
  assert(!scan::requests_transport(Page::Transport, lock, false));
  lock.tick = 68;
  assert(scan::requests_transport(Page::Transport, lock, false));
  assert(!scan::requests_transport(Page::Transport, lock, true));
  assert(!scan::requests_transport(Page::Life, lock, false));
  lock.holo = false;
  assert(!scan::requests_transport(Page::Transport, lock, false));
  lock.stable = 8;
  assert(scan::requests_transport(Page::Transport, lock, false));
  // The actual TFT and the action resolver must agree on the recalled lock.
  lcd.draw(out, lock, true, false, "OK");
  const auto action_color = out.reference[222 * 240 + 179];
  lcd.draw(out, lock, false, true, "OK");
  assert(action_color != out.reference[222 * 240 + 179]);

  for (auto page : {Page::Life, Page::Geology, Page::Subspace, Page::Transport}) {
    //! [scan example]
    scan::ScanFrame f;
    f.advance(page, true);
    lcd.draw(out, f, false, false, "OK");
    //! [scan example]
    out.pixels = out.windows = 0;
    for (int i = 0; i < 100; i++) {
      f.advance(page, true);
      lcd.draw(out, f, false, false, "OK");
    }
    std::printf("page %d: %.2f%% pixels, %.2f windows per frame\n", int(page), out.pixels / 57600.,
                out.windows / 100.);
    out.pixels = 0;
    lcd.draw(out, f, false, false, "OK");
    if (out.pixels)
      std::abort();
    out.bus.invalidate();
    lcd.draw(out, f, false, false, "OK");
    if (out.pixels != 57600)
      std::abort();
  }
  scan::ScanFrame f;
  f.advance(Page::Transport, false);
  f.camera = true;
  // The frame, viewfinder and ToF overlay use the same centered crop. Check every
  // incoming camera coordinate, including the shift of the optical axis.
  constexpr auto body = scan::kNavigation.layout().body;
  constexpr int shift = body.x + body.width / 2 - 120;
  int samples = 0;
  lcd.draw(out, f, false, false, "OK", [&](int x, int y, uint16_t) {
    assert(x + shift >= body.x && x + shift < body.x + body.width && y >= 30 && y < 200);
    ++samples;
    return static_cast<uint16_t>(x);
  });
  assert(samples == body.width * 170);
  assert(out.reference[115 * 240 + 120 + shift] == (120 << 8));
  // Same overlay, different camera content.
  for (int i = 1; i <= 3; ++i) {
    out.pixels = 0;
    lcd.draw(out, f, false, false, "OK",
             [i](int, int, uint16_t ink) { return ink ? ink : uint16_t(i); });
    if (!out.pixels)
      std::abort();
  }
  for (int ms = 0; ms <= 3900; ms += 100)
    lcd.beam(out, ms, f, [](int, int, uint16_t ink, bool gone) {
      return ink ? ink : uint16_t(gone ? 10 : 20);
    });
  std::puts("PASS: full reference equals region replay, idle, wake, camera and transport");
}
