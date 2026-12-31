#pragma once
#include "../../main/door.hpp"
#include "../../main/interface.hpp"
#include "../../main/transfers.hpp"
#include <assert.h>
#include <stdio.h>

// Draw a 240-square ST7789 and a 128x64 SSD1306 at native pixel scale.
template <class Sink> struct Preview : scan::Interface<Preview<Sink>> {
  Sink sink;
  unsigned lines = 0, pages = 0;
  scan::Transfers &transfers;
  Preview(Sink s, scan::Transfers &t)
      : sink(s)
      , transfers(t) {}
  void window(int y, int h) { assert(y == int(lines) && y + h <= 240); }
  void line(int y, const uint16_t *data) {
    assert(y == int(lines));
    transfers.line(y, data, [this](const auto &r) {
      uint16_t row[240];
      for (int i = 0; i < r.height; ++i) {
        for (int x = 0; x < r.width; ++x)
          row[x] = __builtin_bswap16(r.pixels[i * r.width + x]);
        sink(r.x, r.y + i, row, r.width);
      }
    });
    ++lines;
  }
  bool oled_start() { return true; }
  void oled_page(int page, const uint8_t *data) {
    assert(data[0] == 0x40 && page == int(pages));
    for (int bit = 0; bit < 8; bit++) {
      uint16_t row[128];
      for (int x = 0; x < 128; x++)
        row[x] = (data[x + 1] & (1 << bit)) ? 0x9ffb : 0;
      sink(256, 88 + page * 8 + bit, row, 128);
    }
    ++pages;
  }
  void scene(int step) {
    using namespace survey;
    Panel panel;
    panel.live = {"23.6 C", "48.2 % RH", "362 LX", "12 -8 998", "-58 DBM"};
    bool alt = step == 1 && panel.act(Tricorder);
    if (step == 3) {
      panel.act(Input);
      panel.live.temp[0] = '9';
      panel.act(Pool);
      assert(panel.shown().temp[0] == '2');
    }
    if (step == 4)
      panel.act(Alert);
    auto &sample = panel.shown();
    auto &bank = panel.bank();
    char status[22];
    snprintf(status, sizeof status, "%c %u/%u %s", panel.selected ? 'E' : 'I',
             panel.reviewing ? bank.cursor + 1 : 0, bank.size, panel.message);
    lines = pages = 0;
    this->draw(sample.temp, sample.humidity, sample.light, sample.axes, sample.rf,
               step == 4 ? "LOW 12%" : "BAT 82%", "3.98 V", step == 2, alt, status, panel.reviewing,
               panel.alert);
    assert(lines == 240 && pages == 8);
  }
};
