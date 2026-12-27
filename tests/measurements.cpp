#include "../main/measurements.hpp"
#include "../main/controls.hpp"
#include <assert.h>
using namespace survey;
int main() {
  Key k;
  bool samples[] = {true, false, true, true};
  for (bool b : samples)
    assert(!k.press(b));
  assert(k.press(true));
  for (int i = 0; i < 500; i++)
    assert(!k.press(true));
  for (int i = 0; i < 3; i++)
    assert(!k.press(false));
  assert(!k.press(true) && !k.press(true) && k.press(true));
  uint8_t cell[] = {0xc8, 0}, half[] = {50, 128}, full[] = {102, 0};
  assert(volts(cell) == 4.0 && percent(half) == 51 && percent(full) == 100);

  uint8_t sample[] = {0xbe, 0xef, 0x92};
  assert(valid(sample));
  sample[1] ^= 1;
  assert(!valid(sample));
  uint8_t lo[] = {0, 0}, hi[] = {255, 255}, mid[] = {128, 0}, lux[] = {0x04, 0xb0};
  assert(temperature(lo) == -45 && temperature(hi) == 130);
  assert(humidity(mid) > 50 && humidity(mid) < 50.01);
  assert(light(lux) == 1000);
  uint8_t up[] = {0x80, 0x3e}, down[] = {0x80, 0xc1};
  assert(mg(up) == 1000 && mg(down) == -1000);
}
