#pragma once
#include "driver/gpio.h"
#include "driver/spi_master.h"
#include "i2c.hpp"
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <thread>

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

class Panels {
  spi_device_handle_t spi{};
  espp::I2c &bus;
  static constexpr auto dc = GPIO_NUM_1, reset = GPIO_NUM_2;
  void send(bool data, const void *bytes, size_t n) {
    gpio_set_level(dc, data);
    spi_transaction_t tx{};
    tx.length = n * 8;
    tx.tx_buffer = bytes;
    ESP_ERROR_CHECK(spi_device_polling_transmit(spi, &tx));
  }
  void cmd(uint8_t op, std::initializer_list<uint8_t> args = {}) {
    send(false, &op, 1);
    if (args.size())
      send(true, args.begin(), args.size());
  }
  void band(int y, int h, uint16_t color, const char *text, int scale = 3) {
    cmd(0x2b, {0, uint8_t(y), 0, uint8_t(y + h - 1)});
    cmd(0x2c);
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
      send(true, pixels, sizeof pixels);
    }
  }

public:
  explicit Panels(espp::I2c &i)
      : bus(i) {}
  void init() {
    using namespace std::chrono_literals;
    gpio_set_direction(dc, GPIO_MODE_OUTPUT);
    gpio_set_direction(reset, GPIO_MODE_OUTPUT);
    gpio_set_level(reset, 0);
    std::this_thread::sleep_for(15ms);
    gpio_set_level(reset, 1);
    std::this_thread::sleep_for(150ms);
    spi_bus_config_t cfg{};
    cfg.sclk_io_num = 7;
    cfg.mosi_io_num = 9;
    cfg.miso_io_num = cfg.quadwp_io_num = cfg.quadhd_io_num = -1;
    ESP_ERROR_CHECK(spi_bus_initialize(SPI2_HOST, &cfg, SPI_DMA_CH_AUTO));
    spi_device_interface_config_t dev{};
    dev.clock_speed_hz = 16000000;
    dev.spics_io_num = 4;
    dev.queue_size = 1;
    ESP_ERROR_CHECK(spi_bus_add_device(SPI2_HOST, &dev, &spi));
    cmd(0x11);
    std::this_thread::sleep_for(150ms);
    cmd(0x3a, {0x55});
    cmd(0x36, {0});
    cmd(0x21);
    cmd(0x29);
    cmd(0x2a, {0, 0, 0, 239});
    uint8_t oled[] = {0,    0xae, 0xd5, 0x80, 0xa8, 63,  0xd3, 0,    0x40, 0x8d, 0x14, 0x20, 0,
                      0xa1, 0xc8, 0xda, 0x12, 0x81, 127, 0xd9, 0xf1, 0xdb, 0x40, 0xa4, 0xa6, 0xaf};
    bus.write(0x3c, oled, sizeof oled);
  }
  void sleep() {
    cmd(0x28);
    cmd(0x10);
    uint8_t off[] = {0, 0xae, 0x8d, 0x10};
    bus.write(0x3c, off, sizeof off);
    std::this_thread::sleep_for(std::chrono::milliseconds(120));
  }
  void wake() {
    cmd(0x11);
    std::this_thread::sleep_for(std::chrono::milliseconds(120));
    cmd(0x29);
    uint8_t on[] = {0, 0x8d, 0x14, 0xaf};
    bus.write(0x3c, on, sizeof on);
  }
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
    uint8_t window[] = {0, 0x21, 0, 127, 0x22, 0, 7};
    if (!bus.write(0x3c, window, sizeof window))
      return;
    for (auto str : {battery, voltage, status, rf}) {
      for (int half = 0; half < 2; half++) {
        uint8_t page[129] = {0x40};
        int scale = strlen(str) > 10 ? 1 : 2;
        for (int x = 0; str[x] && (x + 1) * 6 * scale <= 128; x++)
          for (int j = 0; j < 5 * scale; j++)
            for (int k = 0; k < 8; k++)
              if (glyph(str[x])[j / scale] & (1 << ((half * 8 + k) / 2)))
                page[1 + x * 6 * scale + j] |= 1 << k;
        bus.write(0x3c, page, sizeof page);
      }
    }
  }
};
} // namespace scan
