#include "controls.hpp"
#include "esp_event.h"
#include "esp_netif.h"
#include "esp_wifi.h"
#include "logger.hpp"
#include "measurements.hpp"
#include "nvs_flash.h"
#include "panels.hpp"
#include "task.hpp"
#include <atomic>
using namespace survey;

using namespace std::chrono_literals;
namespace {
std::atomic<bool> enabled{true}, hold{false}, alternate{false};
void buttons() {
  constexpr gpio_num_t pins[] = {GPIO_NUM_43, GPIO_NUM_44, GPIO_NUM_8};
  for (auto pin : pins) {
    ESP_ERROR_CHECK(gpio_reset_pin(pin));
    ESP_ERROR_CHECK(gpio_set_direction(pin, GPIO_MODE_INPUT));
    ESP_ERROR_CHECK(gpio_set_pull_mode(pin, GPIO_PULLUP_ONLY));
  }
  Key keys[3];
  while (true) {
    if (keys[0].press(!gpio_get_level(pins[0])))
      alternate = !alternate.load();
    if (keys[1].press(!gpio_get_level(pins[1])))
      hold = !hold.load();
    if (keys[2].press(!gpio_get_level(pins[2])))
      enabled = !enabled.load();
    std::this_thread::sleep_for(10ms);
  }
}
void radio(void *arg) {
  auto &level = *static_cast<std::atomic<int> *>(arg);
  wifi_scan_config_t cfg{};
  cfg.scan_type = WIFI_SCAN_TYPE_PASSIVE;
  bool started = false;
  while (true) {
    if (!enabled.load()) {
      if (started)
        ESP_ERROR_CHECK(esp_wifi_stop());
      started = false;
      level = 0;
      std::this_thread::sleep_for(100ms);
      continue;
    }
    if (!started) {
      ESP_ERROR_CHECK(esp_wifi_start());
      started = true;
    }
    wifi_ap_record_t strongest{};
    uint16_t count = 1;
    if (esp_wifi_scan_start(&cfg, true) == ESP_OK &&
        esp_wifi_scan_get_ap_records(&count, &strongest) == ESP_OK && count)
      level = strongest.rssi;
    else
      level = 0;
    for (int i = 0; i < 100 && enabled.load(); ++i)
      std::this_thread::sleep_for(100ms);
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
  if (xTaskCreate(radio, "Spectrum", 4096, &dbm, 3, nullptr) != pdPASS)
    log.error("Radio task unavailable");
  char t[20] = "-- C", h[20] = "-- % RH", lux[20] = "-- LX", xyz[24] = "-- -- --";
  espp::Task sampler(
      {.callback = [&](auto &mutex, auto &cv) -> bool {
         auto next = std::chrono::steady_clock::now() + 1s;
         char rf[20] = "-- DBM", battery[20] = "BAT --", voltage[20] = "-- V";
         uint8_t trigger[] = {0x24, 0}, data[6]{}, axes[] = {0xa8};
         uint8_t vreg = 2, sreg = 4;
         if (bus.write(0x36, &vreg, 1) && bus.read(0x36, data, 2)) {
           snprintf(voltage, sizeof voltage, "%.2f V", volts(data));
           if (bus.write(0x36, &sreg, 1) && bus.read(0x36, data, 2)) {
             auto soc = percent(data);
             snprintf(battery, sizeof battery, "%s %u%%", soc <= 15 ? "LOW" : "BAT", soc);
           }
         }
         bool frozen = hold.load();
         if (!frozen) {
           strcpy(t, "-- C");
           strcpy(h, "-- % RH");
           strcpy(lux, "-- LX");
           strcpy(xyz, "-- -- --");
           if (bus.write(0x44, trigger, 2)) {
             std::this_thread::sleep_for(20ms);
             if (bus.read(0x44, data, 6) && valid(data) && valid(data + 3)) {
               snprintf(t, sizeof t, "%.1f C", temperature(data));
               snprintf(h, sizeof h, "%.1f %% RH", humidity(data + 3));
             }
           }
           if (bus.read(0x23, data, 2))
             snprintf(lux, sizeof lux, "%.0f LX", light(data));
           if (bus.write(0x18, axes, 1) && bus.read(0x18, data, 6))
             snprintf(xyz, sizeof xyz, "%d %d %d", mg(data), mg(data + 2), mg(data + 4));
         }
         if (!enabled.load())
           strcpy(rf, "RF OFF");
         else if (int signal = dbm.load())
           snprintf(rf, sizeof rf, "%d DBM", signal);
         panels.draw(t, h, lux, xyz, rf, battery, voltage, frozen, alternate.load());
         log.info("{} | {} | {} | mg {} | {} | {} {} | {}", t, h, lux, xyz, rf, battery, voltage,
                  frozen ? "HOLD" : "LIVE");
         std::unique_lock lock(mutex);
         cv.wait_until(lock, next);
         return false;
       },
       .task_config = {.name = "Survey", .stack_size_bytes = 8192}});
  if (!sampler.start()) {
    log.error("Survey task failed");
    return;
  }
  buttons();
}
