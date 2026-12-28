#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "qemu.hpp"
#include "simulator.hpp"
#include <unistd.h>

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
    board.write_lcd_lines(0, 0, 239, 239, sim.tft);
    board.write_lcd_lines(256, 88, 383, 151, sim.oled);
    printf("SURVEY_UI %s\n", sim.state);
    fflush(stdout);
    while (read(STDIN_FILENO, &key, 1) != 1)
      vTaskDelay(pdMS_TO_TICKS(10));
  }
}
