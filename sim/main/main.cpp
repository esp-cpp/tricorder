#include "../../main/depth.hpp"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "preview.hpp"
#include "qemu.hpp"
#include <unistd.h>
extern "C" void app_main() {
  auto &board = espp::Qemu::get();
  if (!board.initialize_display(
          {.width = 400, .height = 240, .pixel_buffer_size = 2400, .double_buffered = false})) {
    printf("QEMU display unavailable\n");
    return;
  }
  // One synchronous transfer per screen. The real boards still stream rows.
  static espp::Qemu::Pixel tft[240 * 240], oled[128 * 64];
  static_assert(sizeof(tft[0]) == 2);
  auto write = [](int x, int y, const uint16_t *data, int width) {
    auto *dst = x == 0 ? tft + y * 240 : oled + (y - 88) * 128;
    memcpy(static_cast<void *>(dst), data, width * 2);
  };
  Preview screen(write);
  using namespace survey;
  static Panel panel;
  static scan::DepthView depth;
  using scan::Page;
  Page page = Page::Field;
  scan::Trace trace;
  bool motion = false, radar_ok = true, camera_ok = true;
  int warm = 0, depth_mode = 0;
  bool frozen = false, rf = true, closed = false, scans = true;
  int volume = 20, sample = 0, reading = 0;
  constexpr char controls[] = "apstxfnrkie";
  static_assert(sizeof(controls) == Count + 1);
  // The serial transport supplies debounced button actions. Uppercase means ACPT+key.
  char key = '.';
  for (;;) {
    auto previous = page;
    if (key == 'z')
      closed = !closed;
    else if (!closed) {
      if (key == 'm')
        page = scan::next(page);
      if (key == 'b')
        depth_mode = (depth_mode + 1) % 3;
      if (key == 'q')
        page = Page::Attitude;
      if (key == 'j')
        page = Page::Inertial;
      if (key == 'y')
        page = Page::Overlay;
      if (key == 'v')
        page = Page::Depth;
      if (key == 'c')
        page = Page::Camera;
      if (key == 'd')
        page = Page::Presence;
      if (key == 'g')
        motion = !motion;
      if (key == 'u')
        camera_ok = !camera_ok;
      if (key == 'o') {
        radar_ok = !radar_ok;
        warm = 2;
      }
      if (key == 'h')
        frozen = !frozen;
      if (key == 'w')
        rf = !rf;
      if (key == 'F' || key == 'R' || key == 'T' || key == 'P') {
        panel.act(Accept);
        if (key == 'T')
          panel.message = "PLAY";
        else if (key == 'P') {
          scans = !scans;
          panel.message = scans ? "SOUND ON" : "QUIET";
        } else {
          volume += key == 'F' ? 10 : -10;
          if (volume < 0)
            volume = 0;
          if (volume > 30)
            volume = 30;
          static const char *levels[] = {"MUTED", "VOL 10", "VOL 20", "VOL 30"};
          panel.message = levels[volume / 10];
        }
      }
      if (key && strchr(controls, key)) {
        if (panel.act(static_cast<Action>(strchr(controls, key) - controls)))
          page = scan::next(page);
      }
      if (key == '.')
        ++sample;
      if (!frozen)
        reading = sample;
      panel.live = {"23.6 C", "48.2 % RH", "362 LX", "12 -8 998", "-58 DBM"};
      snprintf(panel.live.temp, sizeof panel.live.temp, "%d.%d C", 22 + reading / 10 % 4,
               reading % 10);
      snprintf(panel.live.light, sizeof panel.live.light, "%d LX", 300 + (reading * 17) % 270);
      snprintf(panel.live.axes, sizeof panel.live.axes, "%d -8 998", 12 + reading % 40);
      if (rf)
        snprintf(panel.live.rf, sizeof panel.live.rf, "-%d DBM", 50 + sample % 24);
      else
        strcpy(panel.live.rf, "RF OFF");
    }
    const auto &v = panel.shown();
    auto &b = panel.bank();
    char status[22];
    snprintf(status, sizeof status, "%c %u/%u %s", panel.selected ? 'E' : 'I',
             panel.reviewing ? b.cursor + 1 : 0, b.size, panel.message);
    screen.lines = screen.pages = 0;
    if (closed) {
      memset(static_cast<void *>(tft), 0, sizeof tft);
      memset(static_cast<void *>(oled), 0, sizeof oled);
    } else {
      auto shown = panel.reviewing || panel.alert ? Page::Field : page;
      if (shown == Page::Attitude) {
        trace = {};
        float t = reading * .19f;
        scan::Axis up = scan::Axis{.46f*sinf(t), .42f*cosf(t), 1}.unit();
        auto right = scan::Axis{0,1,0}.cross(up).unit();
        auto forward = up.cross(right);
        auto north = forward*cosf(t)-right*sinf(t);
        scan::Inertial data{up, {56*cosf(t),36*sinf(t),-28}, north*26-up*38};
        if (depth_mode == 1) data.field = {125,0,0};
        depth.attitude(screen, data, depth_mode != 2, frozen);
      } else if (shown == Page::Inertial) {
        trace = {};
        char gyro[24], mag[24];
        snprintf(gyro, sizeof gyro, "%d -2 5", reading % 30 - 15);
        snprintf(mag, sizeof mag, "14 %d 36", reading % 20 - 10);
        screen.inertial(v.axes, gyro, mag, true, frozen, status);
        if (panel.streaming)
          printf("IMU,%s,%s,%s\n", v.axes, gyro, mag);
      } else if (shown == Page::Overlay) {
        trace = {};
        // A moving 100 mm square at 250 mm against a 1.8 m wall. Ray cast the
        // depth sensor and camera separately so registration errors are visible.
        static scan::Overlay overlay;
        scan::Ranges ranges{};
        float center = 12.0f * (std::abs(reading % 20 - 10) - 5);
        auto target = [center](float x, float y) {
          return fabsf(x - center) < 50 && fabsf(y) < 50;
        };
        for (int i = 0; !depth_mode && i < 64; ++i) {
          float x = tanf((i % 8 - 3.5f) * .09817477f), y = tanf((i / 8 - 3.5f) * .09817477f);
          bool front = target(18 + x * 253.6f, y * 253.6f);
          ranges[i] = front ? 254 : 1804;
        }
        overlay.prepare(ranges, depth_mode == 2 ? "NO TOF" : nullptr);
        screen.camera(
            [=](int u, int v) -> uint16_t {
              float x = (u - 119.5f) * 250 / 230.5f, y = (v - 119.5f) * 250 / 230.5f;
              if (target(x, y)) {
                if (fabsf(x - center) > 46 || fabsf(y) > 46)
                  return 0xff59;
                return (x - center) * (x - center) + y * y < 20 * 20 ? 0x4a08 : 0xc446;
              }
              return u % 30 == 0 || v % 30 == 0 ? 0x4a8c : (u / 30 + v / 30) % 2 ? 0x1927 : 0x2129;
            },
            camera_ok, frozen, scan::Echo::Offline, status, &overlay);
      } else if (shown == Page::Depth) {
        trace = {};

        scan::Ranges ranges{};
        for (int i = 0; i < 64; i++) {
          int x = i % 8, y = i / 8, dx = x - 2 - reading % 4, dy = y - 3;
          ranges[i] =
              dx * dx + dy * dy < 5 ? 630 + 20 * dy + reading % 8 * 40 : 1150 + 80 * x + 14 * y;
        }
        ranges[7] = 0;
        if (depth_mode)
          ranges.fill(0);
        depth.show(screen, ranges, frozen, depth_mode == 2 ? "NO SENSOR" : nullptr, status);
      } else if (shown == Page::Presence || shown == Page::Camera) {
        if ((previous != Page::Presence && previous != Page::Camera) || key == 'z' || key == 'a')
          warm = 2;
        if (key == '.' && warm)
          --warm;
        if (!frozen || !trace.count || shown == Page::Camera)
          trace.push(!radar_ok ? scan::Echo::Offline
                     : warm    ? scan::Echo::Warming
                     : motion  ? scan::Echo::Motion
                               : scan::Echo::Clear);
        if (shown == Page::Presence)
          screen.presence(trace, frozen, "BAT 82%", status);
        else
          screen.camera(
              [reading](int x, int y) -> uint16_t {
                // Asymmetric synthetic calibration chart. The target moves with sample time.
                static constexpr uint16_t bars[] = {0xffce, 0x27fa, 0xfc88, 0x6772, 0xad5f, 0xeaf2};
                if (y < 44)
                  return bars[x / 40];
                int dx = x - (38 + (reading * 11) % 164), dy = y - 149;
                int r = dx * dx + dy * dy;
                if (r < 1156)
                  return r < 121 ? 0xffff : r < 529 ? 0x20e6 : 0x06fa;
                if (y >= 208)
                  return (x / 12 % 2) ? 0x7bef : 0x1082;
                if (x % 24 == 0 || y % 24 == 0)
                  return 0x3189;
                return 0x10c4;
              },
              camera_ok, frozen, trace.state, status);
      } else {
        trace = {};
        screen.draw(v.temp, v.humidity, v.light, v.axes, v.rf, "BAT 82%", "3.98 V", frozen,
                    shown == Page::Spectrum, status, panel.reviewing, panel.alert);
      }
      assert(screen.lines == 240 && screen.pages == 8);
      if (panel.streaming)
        printf("SURVEY,%s,%s,%s,%s,%s,BAT 82%%,3.98 V\n", v.temp, v.humidity, v.light, v.axes,
               v.rf);
    }
    board.write_lcd_lines(0, 0, 239, 239, tft);
    board.write_lcd_lines(256, 88, 383, 151, oled);
    printf("SURVEY_UI %d %d %d %d %d %d %d %d %d %d %d %d %d %s\n", closed, int(page), frozen, rf,
           panel.alert, panel.streaming, volume, scans, panel.reviewing, motion, radar_ok,
           camera_ok, depth_mode, status);
    fflush(stdout);
    while (read(STDIN_FILENO, &key, 1) != 1)
      vTaskDelay(pdMS_TO_TICKS(10));
  }
}
