/// @file lid.hpp
/// @brief Debounce the Hall switch before sleep and after wake.
#pragma once

namespace survey {
/// @brief Filter active-low lid transitions with asymmetric sample counts.
///
/// At a nominal 10 ms polling interval, require a sustained field before
/// sleeping and a shorter stable release before restoring the instrument.
struct Lid {
  static constexpr unsigned kCloseSamples = 12, kOpenSamples = 6;
  unsigned count = 0;
  bool closed = false;

  /// @brief Return true only when the debounced open or closed state changes.
  bool update(bool open_pin) {
    if (open_pin != closed) {
      count = 0;
      return false;
    }
    if (++count < (closed ? kOpenSamples : kCloseSamples))
      return false;
    count = 0;
    closed = !closed;
    return true;
  }
};
} // namespace survey
