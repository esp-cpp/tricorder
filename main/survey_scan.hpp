/// @file survey_scan.hpp
/// @brief Keep the sensor state required to replay a scan without hardware.
#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>

#include "optics.hpp"
#include "registration.hpp"

namespace scan {
/// @brief A replayable scan record without borrowed image or sensor pointers.
struct ScanFrame {
  Page page = Page::Field;
  bool holo = false;
  unsigned tick = 0, survey = 0;

  /// @brief Return the animation step in a 100-tick cycle.
  int phase() const { return tick % 100; }

  /// @brief Return animation time in seconds at a nominal 10 Hz.
  float seconds() const { return (tick % 6000) * .1f; }

  /// @brief Return the synthetic phase separation in radians.
  float variance() const { return 1.8f * (1 + cosf(seconds() * .95f)); }

  /// @brief Test the current page and mode for a valid detection or pattern lock.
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

  /// @brief A projected zone in TFT pixels. A zero x coordinate means absent.
  ///
  /// Coordinates are stored once so saved records draw the exact projection used
  /// for acquisition, including the calibrated camera/ToF baseline.
  struct Point {
    uint8_t x = 0, y = 0;
  };
  std::array<Point, 64> spots{};
  int target_x = 120, target_y = 115, radius = 30;
  uint8_t half_width = 30, half_height = 45;
  unsigned locked_at = 0;

  /// @brief Check whether a projected zone is within the near-surface tolerance.
  bool foreground(int i) const { return spots[i].x && mm[i] <= center + std::max(40, center / 12); }

  /// @brief Find the connected surface containing the nearest visible zone.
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
    target_x = 120;
    target_y = 115;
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
    target_x = (left + right) / 2;
    target_y = (top + bottom) / 2;
    half_width = std::clamp((right - left) / 2 + 12, 14, 74);
    half_height = std::clamp((bottom - top) / 2 + 12, 14, 77);
    radius = std::clamp(std::max(right - left, bottom - top) / 2 + 12, 16, 68);
  }

  /// @brief Advance animation time, resetting history when the page or mode changes.
  void advance(Page p, bool simulation) {
    if (page != p || holo != simulation) {
      *this = {};
      page = p;
      holo = simulation;
    } else
      ++tick;
  }

  /// @brief Append a received signal strength in dBm or clear the radio history.
  void signal(bool on, int dbm) {
    radio = on;
    if (!on)
      history.fill(0);
    else {
      std::move(history.begin() + 1, history.end(), history.begin());
      history.back() = dbm >= -127 && dbm < 0 ? dbm : 0;
    }
  }

  /// @brief Update range statistics. Only fresh, stable returns advance the lock.
  void measure(const std::array<uint16_t, 64> &data, bool connected, bool fresh,
               const Registration &cal = kOptics) {
    tof = connected;
    mm = data;
    int last = center, old_x = target_x, old_y = target_y;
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
        std::abs(center - last) > 35 || !aimed() || std::abs(old_x - target_x) > 16 ||
        std::abs(old_y - target_y) > 16)
      stable = 0;
    else if (fresh)
      stable = std::min(8, stable + 1);
    if (!locked && stable == 8)
      locked_at = tick;
  }

  /// @brief Check that the bracket center is within the central acquisition area.
  bool aimed() const { return std::abs(target_x - 120) < 30 && std::abs(target_y - 120) < 30; }

  /// @brief Capture a compact 24 by 18 luminance preview and angular rate for recall.
  template <typename Pixel> void preview(bool valid, int gyro, Pixel pixel) {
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
