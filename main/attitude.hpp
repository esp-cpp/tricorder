/// @file attitude.hpp
/// @brief Map inertial measurements to a tilt-compensated magnetic heading.
#pragma once

#include <cmath>

namespace scan {
/// @brief Three components in the instrument coordinate system.
///
/// Instrument coordinates: +X right, +Y scanner nose, +Z out of the TFT.
struct Axis {
  float x, y, z;
  Axis operator+(const Axis &b) const { return {x + b.x, y + b.y, z + b.z}; }
  Axis operator-(const Axis &b) const { return {x - b.x, y - b.y, z - b.z}; }
  Axis operator*(float k) const { return {x * k, y * k, z * k}; }
  float dot(const Axis &b) const { return x * b.x + y * b.y + z * b.z; }
  Axis cross(const Axis &b) const {
    return {y * b.z - z * b.y, z * b.x - x * b.z, x * b.y - y * b.x};
  }
  float norm() const { return sqrtf(dot(*this)); }
  Axis unit() const {
    float n = norm();
    return n > 1e-5f ? *this * (1 / n) : Axis{};
  }
};

/// @brief Acceleration in g, angular rate in degrees per second and field in microteslas.
struct Inertial {
  Axis accel, rate, field; // g, deg/s, uT in common axes
};

/// @brief Rotate AK09916 axes into the accelerometer coordinate system.
inline Axis align_field(const Axis &raw) {
  // DS-000189 figures 12-13. Enter installed hard-iron midpoint and
  // diagonal soft-iron gains in raw AK09916 coordinates before axis mapping.
  constexpr Axis bias{0, 0, 0}, gain{1, 1, 1};
  Axis m = raw - bias;
  return {m.x * gain.x, -m.y * gain.y, -m.z * gain.z};
}

/// @brief Body orientation and validity flags for magnetic north and level estimates.
struct Attitude {
  Axis east, north, up;
  bool level_ok, compass;
  int heading, pitch, roll;
  explicit Attitude(const Inertial &data) {
    constexpr float degrees = 57.2957795f;
    float g = data.accel.norm(), field = data.field.norm();
    level_ok = g > .8f && g < 1.2f;
    up = g > .01f ? data.accel.unit() : Axis{0, 0, 1};
    Axis nose{0, 1, 0};
    Axis right = nose.cross(up);
    Axis horizontal = data.field - up * data.field.dot(up);
    compass = level_ok && right.norm() > .1f && field >= 20 && field <= 75 && horizontal.norm() > 5;
    // Fall back to a nose-relative tilt display if north is indeterminate.
    east = compass               ? horizontal.cross(up).unit()
           : right.norm() > .01f ? right.unit()
                                 : Axis{1, 0, 0}.cross(up).unit();
    north = up.cross(east);
    heading = (360 + int(lroundf(degrees * atan2f(east.y, north.y)))) % 360;
    pitch = lroundf(degrees * atan2f(up.y, right.norm()));
    roll = lroundf(degrees * atan2f(-up.x, up.z));
  }

  /// @brief Convert a body vector to east, up and negative north for render3d.
  Axis world(const Axis &v) const { return {east.dot(v), up.dot(v), -north.dot(v)}; }
};
} // namespace scan
