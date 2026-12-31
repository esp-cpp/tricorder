/// @file target.hpp
/// @brief Generate consistent depth samples and camera pixels for the moving test target.
#pragma once

#include "../../main/registration.hpp"

/// @brief Simulate a sample canister observed by both forward sensors.
///
/// A sample canister on a lab bench. The camera and depth grid see the
/// same foreground silhouette through the calibrated rays.
struct Target {
  int step;
  int offset() const {
    int k = step % 32;
    return k < 6 ? (k - 6) * 12 : k <= 20 ? 0 : k <= 26 ? (k - 20) * 12 : (29 - k) * 24;
  }

  bool moving() const { return step % 32 < 6 || step % 32 > 20; }
  bool hit(int x, int y) const {
    int a = x - 120 - offset(), b = y - 116;
    return std::abs(b) <= 46 && std::abs(a) <= (std::abs(b) > 40 ? 25 : 30);
  }

  /// @brief Return the synthetic axial distance for a ToF zone in millimetres.
  int range(int i) const {
    auto s = scan::kOptics.project(i, 540);
    return hit(int(s.u), int(s.v)) ? 540 : 1480;
  }

  static uint16_t rgb(int r, int g, int b) { return ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3); }

  /// @brief Sample the live scene or the revealed background in RGB565.
  uint16_t pixel(int x, int y, bool empty = false, int live = -1) const {
    const int u = x - 120 - offset();
    if (!empty && hit(x, y)) {
      const int a = std::abs(u), b = std::abs(y - 116);
      int light = 198 - a * 4 - u;
      if (b > 36 || (b < 34 && b > 30)) {
        if (b == 40 || b == 32)
          return 0xfeb0;
        return rgb(light, light, light + 10);
      }
      if (b >= 34 || a >= 27)
        return 0x1946;
      if (b < 23 && a < 19) {
        if (a == 18 || b == 22)
          return 0xfebb;
        if (b < 16 && a < 12) {
          if (y > 125)
            return 0x52ca;
          return (y + (live < 0 ? step : live)) % 17 < 3 ? 0xe7ff
                                                         : rgb(20, 190 - a * 5, 230 - a * 6);
        }
        return 0x1125;
      }
      return rgb(light, light / 2, 24);
    }
    if (y > 154) {
      if (!empty && u * u + 16 * (y - 165) * (y - 165) < 1800)
        return 0x10e4;
      int light = (y - 155) / 3 + 40;
      if ((y - 156) % 18 == 0 || (x + 2 * y) % 43 == 0)
        return 0x31c9;
      return rgb(light, light + 8, light + 22);
    }
    int col = (x + (live < 0 ? step : live) / 3) % 60;
    if (col < 3 || y == 59 || y == 150)
      return 0x10e4;
    if (y > 64 && y < 69 && col < 46 && col > 9)
      return 0xfc48;
    if (y > 83 && y < 114 && col > 9 && col < 48)
      return y % 6 < 2 ? 0x424a : 0x18c5;
    int light = 21 + col / 3 + (155 - y) / 5;
    return rgb(light, light + 9, light + 24);
  }
  // Bit 0 of RGB565 blue marks the guest overlay in this viewport only.
  // A browser can replace the background locally without sharing webcam pixels.
  uint16_t operator()(int x, int y, uint16_t ink) const {
    return ink ? ink | 1 : pixel(x, y) & 0xfffe;
  }
};
