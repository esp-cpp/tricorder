/// @file panels.hpp
/// @brief Send completed TFT regions over SPI and OLED pages over I2C.
#pragma once

#include <chrono>
#include <cstdint>
#include <initializer_list>
#include <thread>

#include "driver/gpio.h"
#include "driver/spi_master.h"
#include "i2c.hpp"

#include "interface.hpp"
#include "oled_cache.hpp"
#include "transfers.hpp"

namespace scan {
/// @brief Hardware output adapter for the main TFT and door OLED.
class Panels : public Interface<Panels> {
  friend class Interface<Panels>;
  friend class DepthView;
  friend class ScanDisplay;
  spi_device_handle_t spi_{};
  espp::I2c &bus_;
  static constexpr auto kDataCommand = GPIO_NUM_1, kReset = GPIO_NUM_2;
  void send(bool data, const void *bytes, size_t n) {
    gpio_set_level(kDataCommand, data);
    spi_transaction_t tx{};
    tx.length = n * 8;
    tx.tx_buffer = bytes;
    ESP_ERROR_CHECK(spi_device_polling_transmit(spi_, &tx));
  }

  void cmd(uint8_t op, std::initializer_list<uint8_t> args = {}) {
    send(false, &op, 1);
    if (args.size())
      send(true, args.begin(), args.size());
  }
  Transfers transfers_{Transfers::Order::Spi};
  void window(int, int) {}
  void line(int y, const uint16_t *data) {
    transfers_.line(y, data, [this](const auto &r) {
      cmd(0x2a, {0, uint8_t(r.x), 0, uint8_t(r.x + r.width - 1)});
      cmd(0x2b, {0, uint8_t(r.y), 0, uint8_t(r.y + r.height - 1)});
      cmd(0x2c);
      send(true, r.bytes(), r.count() * sizeof(uint16_t));
    });
  }
  OledCache oled_cache_;
  void oled_page(int index, const uint8_t *page) {
    oled_cache_.send(index, page,
                     [this](const uint8_t *bytes, size_t n) { return bus_.write(0x3c, bytes, n); });
  }

public:
  /// @brief Borrow the shared I2C bus for the lifetime of the panels.
  explicit Panels(espp::I2c &i)
      : bus_(i) {}

  /// @brief Initialize both panels and invalidate the transfer histories.
  void init() {
    transfers_.invalidate();
    oled_cache_.invalidate();
    using namespace std::chrono_literals;
    gpio_set_direction(kDataCommand, GPIO_MODE_OUTPUT);
    gpio_set_direction(kReset, GPIO_MODE_OUTPUT);
    gpio_set_level(kReset, 0);
    std::this_thread::sleep_for(15ms);
    gpio_set_level(kReset, 1);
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
    ESP_ERROR_CHECK(spi_bus_add_device(SPI2_HOST, &dev, &spi_));
    cmd(0x11);
    std::this_thread::sleep_for(150ms);
    cmd(0x3a, {0x55});
    cmd(0x36, {0});
    cmd(0x21);
    cmd(0x29);
    cmd(0x2a, {0, 0, 0, 239});
    uint8_t oled[] = {0,    0xae, 0xd5, 0x80, 0xa8, 63,  0xd3, 0,    0x40, 0x8d, 0x14, 0x20, 0,
                      0xa1, 0xc8, 0xda, 0x12, 0x81, 127, 0xd9, 0xf1, 0xdb, 0x40, 0xa4, 0xa6, 0xaf};
    bus_.write(0x3c, oled, sizeof oled);
  }

  /// @brief Turn off the OLED charge pump and put the TFT into sleep mode.
  void sleep() {
    cmd(0x28);
    cmd(0x10);
    uint8_t off[] = {0, 0xae, 0x8d, 0x10};
    bus_.write(0x3c, off, sizeof off);
    std::this_thread::sleep_for(std::chrono::milliseconds(120));
  }

  /// @brief Wake both panels and force the next complete redraw.
  void wake() {
    transfers_.invalidate();
    oled_cache_.invalidate();
    cmd(0x11);
    std::this_thread::sleep_for(std::chrono::milliseconds(120));
    cmd(0x29);
    uint8_t on[] = {0, 0x8d, 0x14, 0xaf};
    bus_.write(0x3c, on, sizeof on);
  }
};
} // namespace scan
