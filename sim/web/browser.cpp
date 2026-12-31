/// @file
/// @brief Expose a simulator instance and its framebuffer views to JavaScript.
#include <emscripten.h>

#include "../main/simulator.hpp"

static Simulator<uint16_t> sim;
extern "C" {
/// @brief Advance by one key event and borrow the resulting status string.
EMSCRIPTEN_KEEPALIVE const char *step(int key) {
  sim.step(static_cast<char>(key));
  return sim.state;
}
/// @brief Borrow the latest streamed record.
EMSCRIPTEN_KEEPALIVE const char *csv() { return sim.csv; }
/// @brief Borrow the start and exclusive end columns of each eight-row strip.
EMSCRIPTEN_KEEPALIVE const uint16_t *spans() { return &sim.spans[0][0]; }
/// @brief Borrow the 240 by 240 native RGB565 display.
EMSCRIPTEN_KEEPALIVE const uint16_t *tft() { return sim.tft; }
/// @brief Borrow the 128 by 64 OLED preview in native RGB565.
EMSCRIPTEN_KEEPALIVE const uint16_t *oled() { return sim.oled; }
}
