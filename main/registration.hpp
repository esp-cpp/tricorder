/// @file registration.hpp
/// @brief Project range zones into the rectified camera view.
#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>

namespace scan {
/// @brief Camera intrinsics, sensor pose and ToF grid orientation.
///
/// Rectified 240-square preview, origin at top left. Measure intrinsics for the
/// actual crop. Camera coordinates are right, down, forward, in millimetres.
struct Registration {
  float fx = 230.5f, fy = 230.5f, cx = 119.5f, cy = 119.5f;
  float tx = 18, ty = 0, tz = -3.6f;
  float horizontal = 45, vertical = 45;
  // Rows of ToF-to-camera rotation after normalizing the sensor's grid order.
  std::array<float, 9> rotation{1, 0, 0, 0, 1, 0, 0, 0, 1};
  int turns = 0;
  bool mirror = false;

  /// @brief Projected image coordinates in pixels and axial camera depth in millimetres.
  struct Spot {
    float u, v, z;
  };

  /// @brief Project one zone and its axial depth. A nonpositive result depth is invalid.
  Spot project(int zone, float range) const {
    if (range <= 0)
      return {};
    int col = zone % 8, row = zone / 8;
    if (mirror)
      col = 7 - col;
    for (int n = 0; n < turns; ++n) {
      int tmp = col;
      col = 7 - row;
      row = tmp;
    }
    constexpr float step = 3.14159265f / (180 * 8);
    float x = tanf((col - 3.5f) * horizontal * step), y = tanf((row - 3.5f) * vertical * step);
    // VL53L5CX firmware already converts slant range to axial depth.
    float scale = range;
    auto axis = [&](int k) {
      return scale * (rotation[k] * x + rotation[k + 1] * y + rotation[k + 2]);
    };
    float z = tz + axis(6);
    if (z <= 1)
      return {};
    return {cx + fx * (tx + axis(0)) / z, cy + fy * (ty + axis(3)) / z, z};
  }
};

/// @brief Nominal geometry for the prototype, before per-unit calibration.
inline constexpr Registration kOptics{};

/// @brief Range annotations sorted from far to near for a single camera frame.
struct Overlay {
  struct Mark {
    int x, y;
    float z;
    uint16_t ink;
  };
  std::array<Mark, 64> marks{};
  int count = 0;
  char summary[22]{};

  /// @brief Project valid zones and prepare the OLED summary.
  void prepare(const std::array<uint16_t, 64> &ranges, const char *problem,
               const Registration &cal = kOptics) {
    count = 0;
    int nearest = 65536;
    bool any = false;
    for (int i = 0; !problem && i < 64; i++) {
      int d = ranges[i];
      if (!d)
        continue;
      any = true;
      auto p = cal.project(i, d);
      if (p.z <= 0 || p.u < 0 || p.v < 0 || p.u >= 240 || p.v >= 240)
        continue;
      nearest = std::min(nearest, d);
      // Fixed distance bands stay comparable while panning.
      uint16_t ink = d < 400 ? 0xfa46 : d < 800 ? 0xfd40 : d < 1500 ? 0x478d : 0x26df;
      marks[count++] = {int(p.u), int(p.v), p.z, ink};
    }
    std::sort(marks.begin(), marks.begin() + count,
              [](const auto &a, const auto &b) { return a.z > b.z; });
    if (count)
      snprintf(summary, sizeof summary, "%d MM %d/64", nearest, count);
    else
      snprintf(summary, sizeof summary, "%s", problem ? problem : any ? "OUTSIDE" : "NO TARGET");
  }

  /// @brief Blend marks into a native-endian RGB565 row before SPI byte swapping.
  ///
  /// In-place on one host-order RGB565 scanline, before the shared SPI swap.
  void line(int y, uint16_t *row) const {
    for (int i = 0; i < count; ++i) {
      auto [u, v, z, ink] = marks[i];
      int dy = y - v;
      if (dy < -7 || dy > 7)
        continue;
      for (int x = std::max(0, u - 7); x <= std::min(239, u + 7); ++x) {
        int r = (x - u) * (x - u) + dy * dy;
        if (r > 49)
          continue;
        if (r >= 35 || r <= 2)
          row[x] = ink;
        else
          row[x] = ((row[x] & 0xf7de) >> 1) + ((ink & 0xf7de) >> 1);
      }
    }
  }
};
} // namespace scan
