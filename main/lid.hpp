#pragma once
namespace survey {
// At a nominal 10 ms polling interval, require a sustained field before
// sleeping and a shorter stable release before restoring the instrument.
struct Lid {
  static constexpr unsigned close_samples = 12, open_samples = 6;
  unsigned count = 0;
  bool closed = false;
  bool update(bool open_pin) {
    if (open_pin != closed) {
      count = 0;
      return false;
    }
    if (++count < (closed ? open_samples : close_samples))
      return false;
    count = 0;
    closed = !closed;
    return true;
  }
};
} // namespace survey
