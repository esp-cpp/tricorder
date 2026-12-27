#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "preview.hpp"
#include "qemu.hpp"
extern "C" void app_main() {
  auto &board = espp::Qemu::get();
  if (!board.initialize_display(
          {.width = 400, .height = 240, .pixel_buffer_size = 2400, .double_buffered = false})) {
    printf("QEMU display unavailable\n");
    return;
  }
  // The virtual panel synchronizes each submitted rectangle with its backend.
  // Group eight rows into one update for both the TFT and each OLED page.
  auto write = [&](int x, int y, const uint16_t *data, int width) {
    static espp::Qemu::Pixel strip[400 * 8];
    static_assert(sizeof(strip[0]) == 2);
    memcpy(static_cast<void *>(strip + (y % 8) * width), data, width * 2);
    if (y % 8 == 7)
      board.write_lcd_lines(x, y - 7, x + width - 1, y, strip);
  };
  uint16_t blank[400]{};
  for (int y = 0; y < 240; y++)
    write(0, y, blank, 400);
  Preview screen(write);
  for (int i = 0;; i = (i + 1) % 5) {
    screen.scene(i);
    printf("SURVEY_UI %d %u %u\n", i, screen.lines, screen.pages);
    vTaskDelay(pdMS_TO_TICKS(2500));
  }
}
