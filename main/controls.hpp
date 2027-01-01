/// @file controls.hpp
/// @brief Debounce panel inputs and decode the two fuel gauge registers.
#pragma once

#include <cstdint>

namespace survey {
/// @brief Report one debounced press per press and release cycle.
///
/// One rising edge after three samples, including on release before rearming.
struct Key {
  bool last = false, stable = false;
  unsigned count = 0;
  /// @brief Return true only on the third consecutive pressed sample after release.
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

/// @brief Convert the big-endian cell voltage register to volts.
inline double volts(const uint8_t *p) { return (256 * p[0] + p[1]) * 0.000078125; }

/// @brief Round state of charge to a percentage capped at 100.
inline unsigned percent(const uint8_t *p) {
  unsigned value = p[0] + (p[1] >= 128);
  return value > 100 ? 100 : value;
}
} // namespace survey
