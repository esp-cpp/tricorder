#include "../main/measurements.hpp"
#include "../main/controls.hpp"
#include <cassert>
#include <initializer_list>
using namespace survey;
int main() {
  Key key;
  const auto check_press = [&key](bool down, bool expected = false) {
    const bool pressed = key.press(down);
    assert(pressed == expected);
  };
  for (bool sample : {true, false, true, true})
    check_press(sample);
  check_press(true, true);
  for (int i = 0; i < 500; ++i)
    check_press(true);
  for (int i = 0; i < 3; ++i)
    check_press(false);
  check_press(true);
  check_press(true);
  check_press(true, true);
  constexpr uint8_t cell[] = {0xc8, 0}, half[] = {50, 128}, full[] = {102, 0};
  assert(volts(cell) == 4.0 && percent(half) == 51 && percent(full) == 100);

  uint8_t sample[] = {0xbe, 0xef, 0x92};
  assert(valid(sample));
  sample[1] ^= 1;
  assert(!valid(sample));
  constexpr uint8_t lo[] = {0, 0}, hi[] = {255, 255}, mid[] = {128, 0}, lux[] = {0x04, 0xb0};
  assert(temperature(lo) == -45 && temperature(hi) == 130);
  assert(humidity(mid) > 50 && humidity(mid) < 50.01);
  assert(light(lux) == 1000);
  constexpr uint8_t up[] = {0x80, 0x3e}, down[] = {0x80, 0xc1};
  assert(mg(up) == 1000 && mg(down) == -1000);
}
