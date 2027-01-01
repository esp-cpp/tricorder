/// @file
/// @brief Attach the shared simulator to the ESP32-S3 guest display and UART.
#include <unistd.h>

#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "qemu.hpp"

#include "simulator.hpp"

/// @brief Present one instrument on the QEMU display and accept serial input.
extern "C" void app_main() {
  auto &board = espp::Qemu::get();
  if (!board.initialize_display(
          {.width = 400, .height = 240, .pixel_buffer_size = 2400, .double_buffered = false})) {
    printf("QEMU display unavailable\n");
    return;
  }
  static Simulator<espp::Qemu::Pixel> sim;
  char key = '.';
  for (;;) {
    sim.step(key);
    if (!sim.closed && sim.panel.streaming)
      puts(sim.csv);
    // The emulated panel waits for a display refresh after each rectangle.
    // Present one contiguous band, including clean rows between dirty strips.
    using namespace scan::display;
    int first = kHeight, end = 0;
    for (int i = 0; i < kHeight / kStripHeight; ++i) {
      if (sim.spans[i][1]) {
        first = std::min(first, i * kStripHeight);
        end = (i + 1) * kStripHeight;
      }
    }
    if (end)
      board.write_lcd_lines(0, first, kWidth - 1, end - 1, sim.tft + first * kWidth);
    board.write_lcd_lines(256, 88, 383, 151, sim.oled);
    printf("SURVEY_UI %s\n", sim.state);
    fflush(stdout);
    while (read(STDIN_FILENO, &key, 1) != 1)
      vTaskDelay(pdMS_TO_TICKS(10));
  }
}
