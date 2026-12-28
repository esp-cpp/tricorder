#pragma once
#include "optics.hpp"
#include "registration.hpp"

namespace scan {
// One compact record per scan. Never retain a camera buffer or a sensor pointer.
struct ScanFrame {
  Page page = Page::Field;
  bool holo = false;
  unsigned tick = 0, survey = 0;
  int phase() const { return tick % 100; }
  float seconds() const { return (tick % 6000) * .1f; }
  float variance() const { return 1.8f * (1 + cosf(seconds() * .95f)); }
  bool acquired() const {
    switch (page) {
    case Page::Life:
      return holo ? phase() >= 58 : echo == Echo::Motion;
    case Page::Transport:
      return holo ? phase() >= 68 : stable == 8;
    case Page::Subspace:
      return holo && variance() < .18f;
    default:
      return false;
    }
  }
  Echo echo = Echo::Offline;
  bool tof = false, camera = false, radio = false;
  int nearest = 0, center = 0, zones = 0, rate = -1, stable = 0;
  std::array<uint16_t, 64> mm{};
  std::array<int8_t, 32> history{};
  std::array<uint8_t, 24 * 18> image{};

  // Coordinates are stored once so saved records draw the exact projection used
  // for acquisition, including the calibrated camera/ToF baseline.
  struct Point {
    uint8_t x = 0, y = 0;
  };
  std::array<Point, 64> spots{};
  int targetX = 120, targetY = 115, radius = 30;
  uint8_t halfWidth = 30, halfHeight = 45;
  unsigned lockedAt = 0;
  bool foreground(int i) const { return spots[i].x && mm[i] <= center + std::max(40, center / 12); }
  void locate(const Registration &cal) {
    spots.fill({});
    int seed = -1;
    for (int i = 0; i < 64; i++) {
      if (!mm[i])
        continue;
      auto s = cal.project(i, mm[i]);
      if (!(s.z > 0 && s.u >= 10 && s.u < 230 && s.v >= 28 && s.v < 185))
        continue;
      spots[i] = {uint8_t(s.u), uint8_t(s.v)};
      if (seed < 0 || mm[i] < center) {
        seed = i;
        center = mm[i];
      }
    }
    targetX = 120;
    targetY = 115;
    radius = 30;
    if (seed < 0)
      return;
    // Flood only the contiguous near surface. Two separate objects at the
    // same range should not yield brackets centered in the gap.
    uint8_t todo[64] = {uint8_t(seed)};
    bool used[64] = {};
    used[seed] = true;
    int left = 240, right = 0, top = 240, bottom = 0, n = 1;
    for (int j = 0; j < n; j++) {
      int i = todo[j], x = spots[i].x, y = spots[i].y;
      left = std::min(left, x);
      right = std::max(right, x);
      top = std::min(top, y);
      bottom = std::max(bottom, y);
      for (int k : {i - 8, i + 8, i - 1, i + 1}) {
        if (k < 0 || k >= 64 || std::abs(k % 8 - i % 8) > 1 || used[k] || !foreground(k))
          continue;
        used[k] = true;
        todo[n++] = uint8_t(k);
      }
    }
    targetX = (left + right) / 2;
    targetY = (top + bottom) / 2;
    halfWidth = std::clamp((right - left) / 2 + 12, 14, 74);
    halfHeight = std::clamp((bottom - top) / 2 + 12, 14, 77);
    radius = std::clamp(std::max(right - left, bottom - top) / 2 + 12, 16, 68);
  }
  void advance(Page p, bool simulation) {
    if (page != p || holo != simulation) {
      *this = {};
      page = p;
      holo = simulation;
    } else
      ++tick;
  }
  void signal(bool on, int dbm) {
    radio = on;
    if (!on)
      history.fill(0);
    else {
      std::move(history.begin() + 1, history.end(), history.begin());
      history.back() = dbm >= -127 && dbm < 0 ? dbm : 0;
    }
  }
  void measure(const std::array<uint16_t, 64> &data, bool connected, bool fresh,
               const Registration &cal = optics) {
    tof = connected;
    mm = data;
    int last = center, oldX = targetX, oldY = targetY;
    bool locked = stable == 8;
    nearest = center = zones = 0;
    for (int i = 0; i < 64; i++) {
      int d = mm[i];
      if (!d)
        continue;
      ++zones;
      if (!nearest || d < nearest)
        nearest = d;
    }
    if (page != Page::Transport)
      return;
    if (tof)
      locate(cal);
    else
      spots.fill({});
    // Require real, consecutive central returns, a camera frame and low angular rate.
    if (!camera || !tof || rate < 0 || rate > 8 || !center || !last ||
        std::abs(center - last) > 35 || !aimed() || std::abs(oldX - targetX) > 16 ||
        std::abs(oldY - targetY) > 16)
      stable = 0;
    else if (fresh)
      stable = std::min(8, stable + 1);
    if (!locked && stable == 8)
      lockedAt = tick;
  }
  bool aimed() const { return std::abs(targetX - 120) < 30 && std::abs(targetY - 120) < 30; }
  template <class Pixel> void preview(bool valid, int gyro, Pixel pixel) {
    camera = valid;
    rate = gyro;
    if (!valid) {
      image.fill(0);
      return;
    }
    for (int j = 0; j < 18; j++)
      for (int i = 0; i < 24; i++) {
        uint16_t p = pixel(5 + i * 10, 35 + j * 10);
        image[j * 24 + i] = ((p >> 11) + ((p >> 5) & 63) + (p & 31)) / 32;
      }
  }
};
static_assert(sizeof(ScanFrame) < 832);
} // namespace scan
