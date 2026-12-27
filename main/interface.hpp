#pragma once
#include <stdint.h>
#include <string.h>
namespace scan {
// Five columns per character, bit 0 at the top. Shared by both displays.
inline const uint8_t *glyph(char c) {
  static constexpr char alphabet[] = " 0123456789-.ABCDEFGHIJKLMNOPQRSTUVWXYZ%/";
  static constexpr uint8_t font[][5] = {{},
                                        {62, 81, 73, 69, 62},
                                        {0, 66, 127, 64, 0},
                                        {98, 81, 73, 73, 70},
                                        {34, 65, 73, 73, 54},
                                        {24, 20, 18, 127, 16},
                                        {39, 69, 69, 69, 57},
                                        {60, 74, 73, 73, 48},
                                        {1, 113, 9, 5, 3},
                                        {54, 73, 73, 73, 54},
                                        {6, 73, 73, 41, 30},
                                        {8, 8, 8, 8, 8},
                                        {0, 96, 96, 0, 0},
                                        {126, 9, 9, 9, 126},
                                        {127, 73, 73, 73, 54},
                                        {62, 65, 65, 65, 34},
                                        {127, 65, 65, 34, 28},
                                        {127, 73, 73, 73, 65},
                                        {127, 9, 9, 9, 1},
                                        {62, 65, 73, 73, 122},
                                        {127, 8, 8, 8, 127},
                                        {0, 65, 127, 65, 0},
                                        {32, 64, 65, 63, 1},
                                        {127, 8, 20, 34, 65},
                                        {127, 64, 64, 64, 64},
                                        {127, 2, 12, 2, 127},
                                        {127, 4, 8, 16, 127},
                                        {62, 65, 65, 65, 62},
                                        {127, 9, 9, 9, 6},
                                        {62, 65, 81, 33, 94},
                                        {127, 9, 25, 41, 70},
                                        {38, 73, 73, 73, 50},
                                        {1, 1, 127, 1, 1},
                                        {63, 64, 64, 64, 63},
                                        {31, 32, 64, 32, 31},
                                        {127, 32, 24, 32, 127},
                                        {99, 20, 8, 20, 99},
                                        {3, 4, 120, 4, 3},
                                        {97, 81, 73, 69, 67},
                                        {35, 19, 8, 100, 98},
                                        {32, 16, 8, 4, 2}};
  static_assert(sizeof(font) / 5 == sizeof(alphabet) - 1);
  auto p = strchr(alphabet, c);
  return font[p ? p - alphabet : 0];
}

// CRTP transport keeps hardware transfers and emulated pixels on the same path.
template <class Output> class Interface {
  Output &out() { return static_cast<Output &>(*this); }
  void band(int y, int h, uint16_t color, const char *text, int scale = 3) {
    out().window(y, h);
    int len = strlen(text);
    for (int row = 0; row < h; row++) {
      uint16_t pixels[240]{};
      int bit = (row - (h - 7 * scale) / 2);
      for (int x = 0; x < 240; x++) {
        int u = (x - 17) / scale;
        bool ink = x >= 17 && u / 6 < len && u % 6 < 5 && bit >= 0 && bit < 7 * scale &&
                   (glyph(text[u / 6])[u % 6] & (1 << (bit / scale)));
        pixels[x] = __builtin_bswap16(ink || (x < 10 && row < h - 3) ? color : 0x0843);
      }
      out().line(y + row, pixels);
    }
  }

public:
  void draw(const char *temp, const char *rh, const char *lux, const char *motion, const char *rf,
            const char *battery, const char *voltage, bool frozen, bool alt, const char *status,
            bool review, bool alert) {
    band(0, 36, 0xfcb1,
         alert    ? "ALERT"
         : review ? "RECALL"
         : frozen ? "DATA HOLD"
         : alt    ? "SPECTRUM"
                  : "FIELD / 07",
         3);
    band(36, 54, 0xff2a, alt ? rf : temp, 4);
    band(90, 44, 0x97ff, alt ? voltage : rh);
    band(134, 52, 0xc51f, alt ? battery : lux);
    band(186, 54, 0xfd08, motion, 2);
    if (!out().oled_start())
      return;
    int index = 0;
    const char *rows[] = {battery, voltage, status, rf};
    for (auto str : rows) {
      for (int half = 0; half < 2; half++) {
        uint8_t page[129] = {0x40};
        int scale = strlen(str) > 10 ? 1 : 2;
        for (int x = 0; str[x] && (x + 1) * 6 * scale <= 128; x++)
          for (int j = 0; j < 5 * scale; j++)
            for (int k = 0; k < 8; k++)
              if (glyph(str[x])[j / scale] & (1 << ((half * 8 + k) / 2)))
                page[1 + x * 6 * scale + j] |= 1 << k;
        out().oled_page(index++, page);
      }
    }
  }
};
} // namespace scan
