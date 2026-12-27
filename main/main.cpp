#include "esp_event.h"
#include "esp_netif.h"
#include "esp_wifi.h"
#include "logger.hpp"
#include "nvs_flash.h"
#include "panels.hpp"
#include "task.hpp"
#include <atomic>

using namespace std::chrono_literals;
namespace {
bool valid(const uint8_t *p) {
  uint8_t crc = 0xff;
  for (int i = 0; i < 2; i++) {
    crc ^= p[i];
    for (int b = 0; b < 8; b++)
      crc = (crc << 1) ^ ((crc & 128) ? 0x31 : 0);
  }
  return crc == p[2];
}
int word(const uint8_t *p) { return p[0] * 256 + p[1]; }
int mg(const uint8_t *p) { return static_cast<int16_t>(p[1] * 256 + p[0]) / 16; }
void radio(void *arg) {
  auto &level = *static_cast<std::atomic<int> *>(arg);
  wifi_scan_config_t cfg{};
  cfg.scan_type = WIFI_SCAN_TYPE_PASSIVE;
  while (true) {
    wifi_ap_record_t strongest{};
    uint16_t count = 1;
    if (esp_wifi_scan_start(&cfg, true) == ESP_OK &&
        esp_wifi_scan_get_ap_records(&count, &strongest) == ESP_OK && count)
      level = strongest.rssi;
    else
      level = 0;
    std::this_thread::sleep_for(10s);
  }
}
} // namespace

extern "C" void app_main() {
  espp::Logger log({.tag = "Tricorder", .level = espp::Logger::Verbosity::INFO});
  espp::I2c bus({.sda_io_num = GPIO_NUM_5, .scl_io_num = GPIO_NUM_6, .clk_speed = 100000});
  scan::Panels panels(bus);
  panels.init();
  uint8_t continuous[] = {0x10}, rate[] = {0x20, 0x47}, resolution[] = {0x23, 0x88};
  bus.write(0x23, continuous, 1);
  bus.write(0x18, rate, 2);
  bus.write(0x18, resolution, 2);
  static std::atomic<int> dbm{0};
  ESP_ERROR_CHECK(nvs_flash_init());
  ESP_ERROR_CHECK(esp_netif_init());
  ESP_ERROR_CHECK(esp_event_loop_create_default());
  wifi_init_config_t cfg = WIFI_INIT_CONFIG_DEFAULT();
  ESP_ERROR_CHECK(esp_wifi_init(&cfg));
  ESP_ERROR_CHECK(esp_wifi_set_storage(WIFI_STORAGE_RAM));
  ESP_ERROR_CHECK(esp_wifi_set_mode(WIFI_MODE_STA));
  ESP_ERROR_CHECK(esp_wifi_start());
  if (xTaskCreate(radio, "Spectrum", 4096, &dbm, 3, nullptr) != pdPASS)
    log.error("Radio task unavailable");
  espp::Task sampler({.callback = [&](auto &mutex, auto &cv) -> bool {
                        auto next = std::chrono::steady_clock::now() + 1s;
                        char t[20] = "-- C", h[20] = "-- % RH", lux[20] = "-- LX",
                             xyz[24] = "-- -- --", rf[20] = "-- DBM";
                        uint8_t trigger[] = {0x24, 0}, data[6]{}, axes[] = {0xa8};
                        if (bus.write(0x44, trigger, 2)) {
                          std::this_thread::sleep_for(20ms);
                          if (bus.read(0x44, data, 6) && valid(data) && valid(data + 3)) {
                            snprintf(t, sizeof t, "%.1f C", -45. + 175. * word(data) / 65535);
                            snprintf(h, sizeof h, "%.1f %% RH", 100. * word(data + 3) / 65535);
                          }
                        }
                        if (bus.read(0x23, data, 2))
                          snprintf(lux, sizeof lux, "%.0f LX", word(data) / 1.2);
                        if (bus.write(0x18, axes, 1) && bus.read(0x18, data, 6))
                          snprintf(xyz, sizeof xyz, "%d %d %d", mg(data), mg(data + 2),
                                   mg(data + 4));
                        if (int signal = dbm.load())
                          snprintf(rf, sizeof rf, "%d DBM", signal);
                        panels.draw(t, h, lux, xyz, rf);
                        log.info("{} | {} | {} | mg {} | {}", t, h, lux, xyz, rf);
                        std::unique_lock lock(mutex);
                        cv.wait_until(lock, next);
                        return false;
                      },
                      .task_config = {.name = "Survey", .stack_size_bytes = 8192}});
  if (!sampler.start()) {
    log.error("Survey task failed");
    return;
  }
  while (true)
    std::this_thread::sleep_for(1s);
}
