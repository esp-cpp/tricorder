/// @file
/// @brief Start the handheld, poll its controls and coordinate the sensor and display tasks.
#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <cstdio>
#include <cstring>
#include <mutex>
#include <thread>

#include "esp_event.h"
#include "esp_netif.h"
#include "esp_sleep.h"
#include "esp_wifi.h"
#include "logger.hpp"
#include "nvs_flash.h"
#include "task.hpp"

#include "door.hpp"
#include "head.hpp"
#include "lid.hpp"
#include "measurements.hpp"
#include "motion.hpp"
#include "panels.hpp"
#include "scan_display.hpp"
#include "sound.hpp"

namespace {
using namespace survey;
using namespace std::chrono_literals;

std::atomic<bool> enabled{true}, hold{false};
std::atomic<scan::Page> page{scan::Page::Field};
Panel door;
std::atomic<unsigned> radio_epoch{0};
std::atomic<bool> holodeck{false};
std::mutex guard;
std::atomic<bool> low_battery{false};
constexpr auto kHallPin = GPIO_NUM_3;
std::atomic<bool> sleeping{false};
std::mutex survey_io, radio_io;
bool started = false; // protected by radio_io

void standby(espp::I2c &bus) {
  uint8_t dark = 0xff, mute = 0x7f, off = 0;
  bus.write(0x21, &mute, 1);
  bus.write(0x20, &dark, 1);
  bus.write(0x25, &dark, 1);
  bus.write(0x23, &off, 1);
}
void measure(espp::I2c &bus) {
  uint8_t continuous = 0x10;
  bus.write(0x23, &continuous, 1);
}
void wait_open(Lid &lid) {
  ESP_ERROR_CHECK(gpio_wakeup_enable(kHallPin, GPIO_INTR_HIGH_LEVEL));
  ESP_ERROR_CHECK(esp_sleep_enable_gpio_wakeup());
  while (lid.closed) {
    if (!gpio_get_level(kHallPin)) {
      lid.update(false);
      // A release between the level check and sleep entry can reject sleep.
      if (esp_light_sleep_start() != ESP_OK)
        std::this_thread::sleep_for(10ms);
    } else {
      std::this_thread::sleep_for(10ms);
      lid.update(gpio_get_level(kHallPin));
    }
  }
  ESP_ERROR_CHECK(esp_sleep_disable_wakeup_source(ESP_SLEEP_WAKEUP_GPIO));
  ESP_ERROR_CHECK(gpio_wakeup_disable(kHallPin));
}
void opening(espp::I2c &bus) {
  fx::suspended = false;
  uint8_t crown = fx::powered() ? 0xff : 0x7f;
  bus.write(0x21, &crown, 1);
  fx::cue(fx::Boot);
}
/// @brief Suspend the sensors and displays, wait for Hall release and restore the panel.
void fold(espp::I2c &bus, scan::Panels &panels, scan::Head &head, Motion &motion, Lid &lid) {
  sleeping = true;
  fx::suspended = true;
  {
    std::lock_guard radio_lock(radio_io);
    if (started) {
      esp_wifi_scan_stop();
      ESP_ERROR_CHECK(esp_wifi_stop());
      started = false;
    }
  }
  std::lock_guard survey_lock(survey_io);
  motion.stop();
  head.stop();
  standby(bus);
  panels.sleep();
  wait_open(lid);
  opening(bus);
  panels.wake();
  measure(bus);
  sleeping = false;
}
void buttons(espp::I2c &bus, scan::Panels &panels, scan::Head &head, Motion &motion) {
  Lid lid;
  std::array<Key, Count> remote{};
  bool pending_accept = false;
  unsigned tick = 0;
  Lamps previous{255, 255, 255};
  bool connected = false;
  Key keys[3];
  bool main_connected = false;
  while (true) {
    if (lid.update(gpio_get_level(kHallPin)) && lid.closed) {
      {
        std::lock_guard lock(guard);
        door.finish_beam(true);
      }
      pending_accept = false;
      fold(bus, panels, head, motion, lid);
      tick = 0; // refresh every lamp latch and key expander after standby
      continue;
    }
    if (main_connected || tick % 100 == 0) {
      uint8_t raw = 255;
      main_connected = bus.read(0x21, &raw, 1);
      if (main_connected) {
        for (int k = 0; k < 3; k++) {
          if (!keys[k].press((raw & (16 << k)) == 0))
            continue;
          {
            std::lock_guard lock(guard);
            if (door.beaming && k != 0)
              continue;
            door.finish_beam(true);
            pending_accept = false;
          }
          if (k == 0)
            page = scan::next(page.load());
          if (k == 1)
            hold = !hold.load();
          if (k == 2)
            enabled = !enabled.load();
          fx::cue(k == 2 && !enabled.load() ? fx::Back : fx::Tick);
        }
      }
    }
    // Single-byte transactions only. Register-based sensors are on other addresses.
    if (connected || tick % 100 == 0) {
      uint8_t a = 255, b = 255;
      connected = bus.read(0x24, &a, 1) && bus.read(0x25, &b, 1);
      if (connected) {
        std::lock_guard lock(guard);
        const auto mask = pressed(a, b);
        for (unsigned i = 0; i < Count; i++)
          if (remote[i].press((mask & (1u << i)) != 0)) {
            auto action = static_cast<Action>(i);
            pending_accept = false;
            if (door.beaming) {
              if (action != Alert && action != Tricorder)
                continue;
              door.finish_beam(true);
            }
            if (action == Accept && !door.reviewing && !door.alert &&
                page.load() == scan::Page::Transport) {
              pending_accept = true;
              continue;
            }
            if (remote[Accept].stable && action == Input) {
              door.act(Accept);
              holodeck = !holodeck.load();
              if (!scan::away(page.load()))
                page = scan::Page::Life;
              door.message = holodeck.load() ? "HOLO" : "SCIENCE";
              fx::cue(fx::Tick);
            } else if (remote[Accept].stable && (action == Forward || action == Reverse)) {
              int level = fx::volume.load() + (action == Forward ? 10 : -10);
              level = level < 0 ? 0 : level > 30 ? 30 : level;
              fx::volume = level;
              static constexpr const char *levels[] = {"MUTED", "VOL 10", "VOL 20", "VOL 30"};
              door.message = levels[level / 10];
              fx::cue(fx::Tick);
            } else if (remote[Accept].stable && action == Tricorder) {
              door.message = "PLAY";
              fx::cue(fx::Playback);
            } else if (remote[Accept].stable && action == Pool) {
              fx::scanning = !fx::scanning.load();
              door.message = fx::scanning.load() ? "SOUND ON" : "QUIET";
              fx::cue(fx::Tick);
            } else {
              if (door.act(action))
                page = scan::next(page.load());
              fx::cue(action == Alert && door.alert          ? fx::Alarm
                      : action == Input                      ? fx::Save
                      : action == Erase || action == Reverse ? fx::Back
                                                             : fx::Tick);
            }
          }
        if (pending_accept && !remote[Accept].stable) {
          pending_accept = false;
          const auto selected = page.load();
          if (scan::requests_transport(selected, door.live.frame, door.reviewing) &&
              door.energize(selected, holodeck.load(), beam_clock())) {
            hold = false;
            if (fx::scanning.load())
              fx::cue(fx::Transport);
          } else {
            door.act(Accept);
            fx::cue(fx::Tick);
          }
        }
      } else {
        pending_accept = false;
        remote.fill(Key{});
      }
    }
    Lamps now;
    {
      std::lock_guard lock(guard);
      now = lights(page.load() != scan::Page::Field, hold.load(), enabled.load(), door.reviewing,
                   door.alert, door.streaming, low_battery.load(), (tick / 35) % 2);
    }
    auto output = [&](uint8_t addr, uint8_t value, uint8_t &old) {
      if ((value != old || tick % 100 == 0) && bus.write(addr, &value, 1))
        old = value;
    };
    output(0x20, now.main, previous.main);
    // Quasi-bidirectional P4..6 stay high for input. P7 controls amplifier SD.
    now.crown = (now.crown & 0x0f) | 0x70 | (fx::powered() ? 0x80 : 0);
    output(0x21, now.crown, previous.crown);
    if (connected)
      output(0x25, now.door, previous.door);
    ++tick;
    std::this_thread::sleep_for(10ms);
  }
}

void radio(void *arg) {
  wifi_scan_config_t cfg{};
  cfg.scan_type = WIFI_SCAN_TYPE_PASSIVE;
  while (true) {
    auto &level = *static_cast<std::atomic<int> *>(arg);
    std::unique_lock radio_lock(radio_io);
    if (sleeping.load() || !enabled.load()) {
      if (started)
        ESP_ERROR_CHECK(esp_wifi_stop());
      started = false;
      level = 0;
      radio_lock.unlock();
      std::this_thread::sleep_for(100ms);
      continue;
    }
    if (!started) {
      ESP_ERROR_CHECK(esp_wifi_start());
      started = true;
    }
    wifi_ap_record_t strongest{};
    uint16_t count = 1;
    radio_lock.unlock();
    const auto result = esp_wifi_scan_start(&cfg, true);
    radio_lock.lock();
    if (!started || sleeping.load())
      continue;
    if (result == ESP_OK && esp_wifi_scan_get_ap_records(&count, &strongest) == ESP_OK && count)
      level = strongest.rssi;
    else
      level = 0;
    ++radio_epoch;
    if (enabled.load() && fx::scanning.load() && !scan::away(page.load()))
      fx::cue(fx::Scan);
    radio_lock.unlock();
    for (int i = 0; i < 100 && enabled.load() && !sleeping.load(); ++i)
      std::this_thread::sleep_for(100ms);
  }
}
} // namespace

/// @brief Initialize the handheld and run the input, radio and display tasks.
extern "C" void app_main() {
  using namespace survey;
  using namespace std::chrono_literals;
  espp::Logger log({.tag = "Tricorder", .level = espp::Logger::Verbosity::INFO});
  static espp::I2c bus({.sda_io_num = GPIO_NUM_5,
                        .scl_io_num = GPIO_NUM_6,
                        .timeout_ms = espp::Vl53l5cx::i2c_timeout_ms(100000),
                        .clk_speed = 100000});
  // The unpopulated Sense SD socket shares GPIO7/8/9 with SPI and I2S.
  ESP_ERROR_CHECK(gpio_set_level(GPIO_NUM_21, 1));
  ESP_ERROR_CHECK(gpio_set_direction(GPIO_NUM_21, GPIO_MODE_OUTPUT));
  static scan::Panels panels(bus);
  static scan::ScanDisplay lcars;
  static scan::Head head(bus);
  static Motion motion(bus);
  head.stop();
  gpio_config_t input{};
  input.pin_bit_mask = 1ULL << kHallPin;
  input.mode = GPIO_MODE_INPUT;
  ESP_ERROR_CHECK(gpio_config(&input));
  // Keep the TFT in reset until the Hall switch has made its first conversion.
  ESP_ERROR_CHECK(gpio_set_direction(GPIO_NUM_2, GPIO_MODE_OUTPUT));
  ESP_ERROR_CHECK(gpio_set_level(GPIO_NUM_2, 0));
  standby(bus);
  uint8_t dark[] = {0, 0xae, 0x8d, 0x10};
  bus.write(0x3c, dark, sizeof dark);
  std::this_thread::sleep_for(100ms);
  Lid startup{.closed = true};
  wait_open(startup);
  panels.init();
  if (!fx::init())
    log.error("Audio unavailable");
  if (gpio_get_level(kHallPin))
    opening(bus);
  measure(bus);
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
         std::unique_lock io(survey_io);
         if (sleeping.load()) {
           io.unlock();
           std::this_thread::sleep_for(20ms);
           return false;
         }
         char rf[20] = "-- DBM", battery[20] = "BAT --", voltage[20] = "-- V";
         uint8_t data[6]{};
         uint8_t vreg = 2, sreg = 4;
         if (bus.write(0x36, &vreg, 1) && bus.read(0x36, data, 2)) {
           snprintf(voltage, sizeof voltage, "%.2f V", volts(data));
           if (bus.write(0x36, &sreg, 1) && bus.read(0x36, data, 2)) {
             auto soc = percent(data);
             low_battery = soc <= 15;
             snprintf(battery, sizeof battery, "%s %u%%", soc <= 15 ? "LOW" : "BAT", soc);
           }
         }
         bool frozen = hold.load();
         if (!frozen) {
           strcpy(t, "-- C");
           strcpy(h, "-- % RH");
           strcpy(lux, "-- LX");
           strcpy(xyz, "-- -- --");
           constexpr uint8_t trigger[] = {0x24, 0};
           if (bus.write(0x44, trigger, sizeof trigger)) {
             std::this_thread::sleep_for(20ms);
             if (bus.read(0x44, data, 6) && valid(data) && valid(data + 3)) {
               snprintf(t, sizeof t, "%.1f C", temperature(data));
               snprintf(h, sizeof h, "%.1f %% RH", humidity(data + 3));
             }
           }
           if (bus.read(0x23, data, 2))
             snprintf(lux, sizeof lux, "%.0f LX", light(data));
           motion.sample();
           strcpy(xyz, motion.accel);
         }
         if (!enabled.load())
           strcpy(rf, "RF OFF");
         else if (int signal = dbm.load())
           snprintf(rf, sizeof rf, "%d DBM", signal);
         Reading view;
         char status[22];
         bool stream, review, alert;
         {
           std::lock_guard lock(guard);
           auto &sample = door.live;
           if (!scan::away(page.load()))
             sample.frame.page = scan::Page::Field;
           strcpy(sample.temp, t);
           strcpy(sample.humidity, h);
           strcpy(sample.light, lux);
           strcpy(sample.axes, xyz);
           strcpy(sample.rf, rf);
           view = door.shown();
           stream = door.streaming;
           review = door.reviewing;
           alert = door.alert;
           const auto &bank = door.bank();
           snprintf(status, sizeof status, "%c %u/%u %s", door.selected ? 'E' : 'I',
                    review ? bank.cursor + 1 : 0, bank.size, door.message);
         }
         auto selected = page.load();
         bool simulation = holodeck.load();
         auto shown = review || alert ? scan::Page::Field : selected;
         auto render_scan = [&](bool refresh) {
           uint32_t elapsed;
           {
             std::lock_guard lock(guard);
             elapsed = door.beam_time(beam_clock());
             view.frame = door.live.frame;
           }
           if (elapsed) {
             head.pause_scan();
             const auto &f = view.frame;
             const auto *image = f.holo ? nullptr : head.refresh_viewfinder();
             lcars.beam(panels, elapsed, f, [&](int x, int y, uint16_t ink, bool gone) {
               if (ink || !image)
                 return ink;
               const auto *row = image + 240 * y;
               if (!gone)
                 return row[x];
               // Approximate the hidden surface from both sides of this live row.
               int a = std::max(0, f.target_x - f.half_width - 4);
               int b = std::min(239, f.target_x + f.half_width + 4);
               int w = (x - a) * 32 / (b - a);
               auto blend = [&](int mask) {
                 return (((row[a] & mask) * (32 - w) + (row[b] & mask) * w) >> 5) & mask;
               };
               return uint16_t(blend(0xf800) | blend(0x07e0) | blend(31));
             });
             return;
           }
           auto &f = view.frame;
           bool enter = f.page != shown || f.holo != simulation;
           if (!frozen || enter) {
             const bool was_acquired = !enter && f.acquired();
             f.advance(shown, simulation);
             if (refresh && shown == scan::Page::Transport && !simulation)
               motion.sample();
             head.sample_scan(panels, f, motion.valid ? int(motion.data.rate.norm()) : -1,
                              enabled.load(), dbm.load(), radio_epoch.load());
             const bool newly_acquired = !was_acquired && f.acquired();
             std::lock_guard lock(guard);
             if (!door.beaming && !door.alert && !door.reviewing && page.load() == selected &&
                 holodeck.load() == simulation) {
               door.live.frame = f;
               if (fx::scanning.load() && newly_acquired)
                 fx::cue(fx::Save);
             }
           } else
             head.pause_scan();
           if (shown == scan::Page::Transport && !simulation && head.viewfinder()) {
             const auto *image = head.viewfinder();
             lcars.draw(panels, f, frozen, false, status, [image](int x, int y, uint16_t ink) {
               return ink ? ink : image[y * 240 + x];
             });
           } else
             lcars.draw(panels, f, frozen, false, status);
         };
         if (scan::away(shown))
           render_scan(false);
         else
           head.update(panels, shown, frozen, battery, status);
         if (review && !alert && scan::away(view.frame.page))
           lcars.draw(panels, view.frame, false, true, status);
         else if (shown == scan::Page::Field || shown == scan::Page::Spectrum)
           panels.draw({.reading = view,
                        .battery = battery,
                        .voltage = voltage,
                        .status = status,
                        .frozen = frozen,
                        .spectrum = shown == scan::Page::Spectrum,
                        .review = review,
                        .alert = alert});
         if (shown == scan::Page::Attitude)
           head.graphics().attitude(panels, motion.data, motion.valid, frozen);
         if (shown == scan::Page::Inertial) {
           panels.inertial(xyz, motion.gyro, motion.mag, motion.valid, frozen, status);
           if (stream && motion.valid)
             printf("IMU,%s,%s,%s\n", xyz, motion.gyro, motion.mag);
         }
         if (stream && (shown == scan::Page::Overlay || shown == scan::Page::Depth))
           head.log_depth();
         if (stream)
           printf("SURVEY,%s,%s,%s,%s,%s,%s,%s\n", t, h, lux, xyz, rf, battery, voltage);
         else
           log.info("{} | {} | {} | mg {} | {} | {} {} | {}", t, h, lux, xyz, rf, battery, voltage,
                    status);
         io.unlock();
         // Refresh the viewfinder between one-second environmental samples.
         while (std::chrono::steady_clock::now() < next) {
           std::unique_lock lock(mutex);
           cv.wait_for(lock, shown == scan::Page::Depth ? 240ms : 100ms);
           lock.unlock();
           if (sleeping.load() || page.load() != selected || hold.load() != frozen ||
               holodeck.load() != simulation)
             break;
           if ((scan::away(shown) || shown == scan::Page::Camera || shown == scan::Page::Overlay ||
                shown == scan::Page::Depth || shown == scan::Page::Attitude) &&
               !frozen) {
             std::lock_guard refresh(survey_io);
             if (sleeping.load())
               break;
             {
               std::lock_guard state(guard);
               if (door.reviewing || door.alert)
                 break;
             }
             if (scan::away(shown))
               render_scan(true);
             else if (shown == scan::Page::Attitude) {
               motion.sample();
               head.graphics().attitude(panels, motion.data, motion.valid, false);
             } else {
               head.update(panels, shown, false, battery, status);
             }
           }
         }
         return false;
       },
       .task_config = {.name = "Survey", .stack_size_bytes = 16384}});
  if (!sampler.start()) {
    log.error("Survey task failed");
    return;
  }
  buttons(bus, panels, head, motion);
}
