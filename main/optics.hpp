/// @file optics.hpp
/// @brief Define display pages, radar states and presence history.
#pragma once

#include <cstdint>

namespace scan {
/// @brief Pages in front-panel navigation order.
enum class Page {
  Field,
  Spectrum,
  Presence,
  Camera,
  Depth,
  Overlay,
  Inertial,
  Attitude,
  Life,
  Geology,
  Subspace,
  Transport,
  Count
};

/// @brief Return true for the four animated survey pages.
inline bool away(Page p) { return p >= Page::Life && p < Page::Count; }

/// @brief Advance one page with wraparound.
inline Page next(Page p) { return Page((int(p) + 1) % int(Page::Count)); }

/// @brief Presence sensor state including startup and fault conditions.
enum class Echo { Offline, Warming, Clear, Motion };

/// @brief Return the display label for a radar state.
inline const char *echo_text(Echo e) {
  switch (e) {
  case Echo::Offline:
    return "NO RADAR";
  case Echo::Warming:
    return "WARMING";
  case Echo::Clear:
    return "CLEAR";
  default:
    return "MOTION";
  }
}
/// @brief Keep the most recent 30 presence samples with the newest in bit zero.
struct Trace {
  Echo state = Echo::Offline;
  uint32_t bits = 0;
  int count = 0;
  /// @brief Append a reading or reset history when the radar is unavailable.
  void push(Echo e) {
    state = e;
    if (e == Echo::Offline || e == Echo::Warming) {
      bits = 0;
      count = 0;
      return;
    }
    bits = (bits << 1) | (e == Echo::Motion);
    if (count < 30)
      ++count;
  }
};
} // namespace scan
