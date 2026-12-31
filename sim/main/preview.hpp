/// @file preview.hpp
/// @brief Adapt the panel write protocol to a native-endian pixel sink.
#pragma once

#include <cassert>
#include <cstdio>
#include <utility>

#include "../../main/door.hpp"
#include "../../main/interface.hpp"
#include "../../main/transfers.hpp"

/// @brief Forward synchronous TFT and OLED writes to a simulator or a test sink.
///
/// Draw a 240-square ST7789 and a 128x64 SSD1306 at native pixel scale.
template <typename Sink> struct Preview : scan::Interface<Preview<Sink>> {
  Sink sink;
  unsigned lines = 0, pages = 0;
  scan::Transfers &transfers;
  Preview(Sink s, scan::Transfers &t)
      : sink(std::move(s))
      , transfers(t) {}

  /// @brief Check the requested window against the next expected row.
  void window(int y, int h) const { assert(y == int(lines) && y + h <= 240); }

  /// @brief Expand a completed dirty strip to native-order pixel runs.
  void line(int y, const uint16_t *data) {
    assert(y == int(lines));
    transfers.line(y, data, [this](const auto &r) {
      for (int i = 0; i < r.height; ++i)
        sink(r.x, r.y + i, r.pixels + i * r.width, r.width);
    });
    ++lines;
  }

  /// @brief Expand one vertical SSD1306 page into eight display rows.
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

  /// @brief Draw one deterministic frame for offline UI regression tests.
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
    const auto &bank = panel.bank();
    char status[22];
    snprintf(status, sizeof status, "%c %u/%u %s", panel.selected ? 'E' : 'I',
             panel.reviewing ? bank.cursor + 1 : 0, bank.size, panel.message);
    lines = pages = 0;
    this->draw({.reading = sample,
                .battery = step == 4 ? "LOW 12%" : "BAT 82%",
                .voltage = "3.98 V",
                .status = status,
                .frozen = step == 2,
                .spectrum = alt,
                .review = panel.reviewing,
                .alert = panel.alert});
    assert(lines == 240 && pages == 8);
  }
};
