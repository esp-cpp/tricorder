/// @file motion.hpp
/// @brief Bring up and sample the primary IMU or legacy accelerometer.
#pragma once

#include <cstdio>

#include "i2c.hpp"
#include "icm20948.hpp"

#include "attitude.hpp"
#include "measurements.hpp"

namespace survey {
/// @brief Sample a nine-axis IMU with an accelerometer-only fallback.
///
/// J4 accepts either the Rev L level-shifted breakout or the original LIS3DH.
class Motion {
  using Imu = espp::Icm20948<>;
  espp::I2c &bus;
  Imu imu;
  bool ready = false, legacy = false;
  unsigned retry = 0;

public:
  char accel[24] = "-- -- --", gyro[24] = "-- -- --", mag[24] = "-- -- --";
  scan::Inertial data{};
  bool valid = false;
  explicit Motion(espp::I2c &b)
      : bus(b)
      , imu({.device_address = 0x69,
             .write = [&b](uint8_t a, const uint8_t *p, size_t n) { return b.write(a, p, n); },
             .read = [&b](uint8_t a, uint8_t *p, size_t n) { return b.read(a, p, n); },
             .imu_config = {.magnetometer_mode = Imu::MagnetometerMode::CONTINUOUS_MODE_10_HZ},
             .auto_init = false}) {}

  /// @brief Release the active sensor for standby.
  void stop() {
    std::error_code ec;
    if (ready) {
      imu.set_magnetometer_mode(Imu::MagnetometerMode::POWER_DOWN, ec);
      ec.clear();
      imu.sleep(true, ec);
    }
    if (legacy) {
      uint8_t off[] = {0x20, 0};
      bus.write(0x18, off, sizeof off);
    }
    ready = legacy = valid = false;
    retry = 0;
  }

  /// @brief Refresh the latest body-frame readings and their formatted labels.
  void sample() {
    valid = false;
    snprintf(accel, sizeof accel, "-- -- --");
    std::error_code ec;
    if (!ready && !legacy) {
      if (retry) {
        --retry;
        return;
      }
      retry = 4;
      uint8_t id = 0;
      if (bus.read_at_register(0x69, 0, &id, 1) && id == 0xea) {
        ready = imu.init(ec);
        return; // let the auxiliary magnetometer complete a conversion
      }
      if (bus.read_at_register(0x18, 0x0f, &id, 1) && id == 0x33) {
        uint8_t rate[] = {0x20, 0x47}, resolution[] = {0x23, 0x88};
        legacy =
            bus.write(0x18, rate, sizeof rate) && bus.write(0x18, resolution, sizeof resolution);
      }
      return;
    }
    if (legacy) {
      uint8_t bytes[6];
      legacy = bus.read_at_register(0x18, 0xa8, bytes, sizeof bytes);
      if (legacy)
        snprintf(accel, sizeof accel, "%d %d %d", mg(bytes), mg(bytes + 2), mg(bytes + 4));
      return;
    }
    auto a = imu.read_accelerometer(ec);
    if (ec)
      return stop();
    auto g = imu.read_gyroscope(ec);
    if (ec)
      return stop();
    auto m = imu.read_magnetometer(ec);
    if (ec)
      return stop();
    data = {{a.x, a.y, a.z}, {g.x, g.y, g.z}, scan::align_field({m.x, m.y, m.z})};
    snprintf(accel, sizeof accel, "%.0f %.0f %.0f", a.x * 1000, a.y * 1000, a.z * 1000);
    snprintf(gyro, sizeof gyro, "%.0f %.0f %.0f", g.x, g.y, g.z);
    snprintf(mag, sizeof mag, "%.0f %.0f %.0f", m.x, m.y, m.z);
    valid = true;
  }
};
} // namespace survey
