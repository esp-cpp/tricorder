#pragma once
#include <stdint.h>
namespace survey {
// One rising edge after three samples, including on release before rearming.
struct Key {
  bool last = false, stable = false;
  unsigned count = 0;
  bool press(bool down) {
    if (last != down) {
      count = 0;
      last = down;
    }
    if (count < 3)
      ++count;
    if (count != 3 || down == stable)
      return false;
    stable = down;
    return down;
  }
};
inline double volts(const uint8_t *p) { return (256 * p[0] + p[1]) * 0.000078125; }
inline unsigned percent(const uint8_t *p) {
  unsigned value = p[0] + (p[1] >= 128);
  return value > 100 ? 100 : value;
}
} // namespace survey
