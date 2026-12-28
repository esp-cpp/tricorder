#pragma once
#include <stdint.h>
namespace scan {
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
inline bool away(Page p) { return p >= Page::Life && p < Page::Count; }
inline Page next(Page p) { return Page((int(p) + 1) % int(Page::Count)); }
enum class Echo { Offline, Warming, Clear, Motion };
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
struct Trace {
  Echo state = Echo::Offline;
  uint32_t bits = 0;
  int count = 0;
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
