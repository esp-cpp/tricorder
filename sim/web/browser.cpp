#include "../main/simulator.hpp"
#include <emscripten.h>

static Simulator<uint16_t> sim;
extern "C" {
EMSCRIPTEN_KEEPALIVE const char *step(int key) {
  sim.step(static_cast<char>(key));
  return sim.state;
}
EMSCRIPTEN_KEEPALIVE const char *csv() { return sim.csv; }
EMSCRIPTEN_KEEPALIVE const uint16_t *spans() { return &sim.spans[0][0]; }
EMSCRIPTEN_KEEPALIVE const uint16_t *tft() { return sim.tft; }
EMSCRIPTEN_KEEPALIVE const uint16_t *oled() { return sim.oled; }
}
