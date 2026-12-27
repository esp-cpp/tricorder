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
  bool alt = false, frozen = false, rf = true, closed = false, scans = true;
  int volume = 20, sample = 0, reading = 0;
  constexpr char controls[] = "apstxfnrkie";
  static_assert(sizeof(controls) == Count + 1);
  // The serial transport supplies debounced button actions. Uppercase means ACPT+key.
  char key = '.';
  for (;;) {
    if (key == 'z')
      closed = !closed;
    else if (!closed) {
      if (key == 'm')
        alt = !alt;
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
          alt = !alt;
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
      screen.draw(v.temp, v.humidity, v.light, v.axes, v.rf, "BAT 82%", "3.98 V", frozen, alt,
                  status, panel.reviewing, panel.alert);
      assert(screen.lines == 240 && screen.pages == 8);
      if (panel.streaming)
        printf("SURVEY,%s,%s,%s,%s,%s,BAT 82%%,3.98 V\n", v.temp, v.humidity, v.light, v.axes,
               v.rf);
    }
    board.write_lcd_lines(0, 0, 239, 239, tft);
    board.write_lcd_lines(256, 88, 383, 151, oled);
    printf("SURVEY_UI %d %d %d %d %d %d %d %d %d %s\n", closed, alt, frozen, rf, panel.alert,
           panel.streaming, volume, scans, panel.reviewing, status);
    fflush(stdout);
    while (read(STDIN_FILENO, &key, 1) != 1)
      vTaskDelay(pdMS_TO_TICKS(10));
  }
}
