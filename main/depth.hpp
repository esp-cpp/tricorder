/// @file depth.hpp
/// @brief Compose the 3D depth and inertial views in bounded strips.
#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>

#include "attitude.hpp"
#include "display.hpp"
#include "render3d.hpp"

namespace scan {
/// @brief ToF distances in millimetres in sensor order. Zero means no return.
using Ranges = std::array<uint16_t, 64>;

/// @brief Render the depth surface or the inertial view with one shared mesh workspace.
///
/// Both views occupy the middle 180 rows of the TFT. A five-row 3D strip and
/// its Z buffer are reused after the display has consumed the complete strip.
class DepthView {
  static constexpr int kTop = 30;
  static constexpr int kHeight = display::kHeight - 2 * kTop;
  static constexpr int kRows = 5;
  static_assert(kHeight % kRows == 0);

  // One quad per measured zone, so holes and sharp depth edges remain open.
  using Vertex = espp::render3d::Vertex;
  espp::render3d::Renderer renderer_{{.width = display::kWidth,
                                      .height = kHeight,
                                      .strip_height = kRows,
                                      .max_vertices = 256,
                                      .max_triangles = 160,
                                      .max_meshes = 1,
                                      .background = display::kBackground,
                                      .swap_bytes = false}};
  std::array<Vertex, 256> vertices_{};
  std::array<uint16_t, 256> colors_{};
  std::array<uint16_t, 384> indices_{};
  std::array<uint16_t, display::kWidth * kRows> pixels_{}, depths_{};

  // Compose both renderers in native RGB565 before comparing the final strip.
  template <typename Screen, typename Draw> void present(Screen &screen, Draw &&draw) {
    screen.window(kTop, kHeight);
    for (size_t strip = 0; strip < renderer_.strips(); ++strip) {
      renderer_.render(strip, pixels_, depths_);
      const int first = static_cast<int>(strip) * kRows;
      if (first < 40) {
        const espp::render2d::Raster canvas(
            espp::render2d::Rect{0, first, display::kWidth, kRows},
            [this, first](int x, int y, int count, uint16_t color) {
              std::fill_n(pixels_.data() + (y - first) * display::kWidth + x, count, color);
            });
        draw(canvas);
      }
      for (int row = 0; row < kRows; ++row)
        screen.line(kTop + first + row, pixels_.data() + display::kWidth * row);
    }
  }

  static uint16_t color(float value) {
    // Same distance palette as ESPP's VL53L5CX console.
    constexpr int ramp[][3] = {{48, 18, 59},   {65, 102, 221}, {31, 201, 163}, {162, 234, 42},
                               {250, 186, 25}, {237, 88, 29},  {122, 4, 3}};
    float t = 0.7f + 4.9f * value;
    int i = int(t);
    auto channel = [&](int k) { return ramp[i][k] + (t - i) * (ramp[i + 1][k] - ramp[i][k]); };
    return espp::render3d::rgb565(channel(0), channel(1), channel(2));
  }

public:
  /// @brief Draw instrument orientation, acceleration and angular velocity.
  /// @param s Display accepting complete TFT rows and OLED text.
  /// @param data Calibrated measurements in the body frame.
  /// @param valid Whether the IMU supplied a sample.
  /// @param hold Mark a frozen sample.
  template <typename Screen> void attitude(Screen &s, const Inertial &data, bool valid, bool hold) {
    using namespace espp::render3d;
    Attitude a(data);
    if (!valid || !renderer_.is_valid()) {
      s.depth_label(0, 30, 0x97ff, "IMU 3D");
      s.depth_label(30, 180, 0xfd08, valid ? "NO MEMORY" : "NO 9 AXIS");
      s.depth_label(210, 30, 0xfcb1, "HDG ---");
      s.oled("IMU 3D", "NO DATA", "--", "--");
      return;
    }
    char top[24], angles[24], gravity[16], rate[16];
    if (a.compass)
      snprintf(top, sizeof top, "%s MAG %03d DEG", hold ? "HOLD" : "EST", a.heading);
    else
      snprintf(top, sizeof top, "%s HDG ---", hold ? "HOLD" : "IMU");
    snprintf(angles, sizeof angles, "P %d  R %d DEG", a.pitch, a.roll);
    snprintf(gravity, sizeof gravity, "%.2f G", data.accel.norm());
    snprintf(rate, sizeof rate, "%.0f DPS", data.rate.norm());
    s.depth_label(0, 30, 0xfcb1, top);
    size_t nv = 0, ni = 0;
    auto triangle = [&](const Axis &p, const Axis &q, const Axis &r, uint16_t ink) {
      for (Axis v : {p, q, r}) {
        vertices_[nv].position = Vector(v.x, v.y, v.z);
        colors_[nv] = ink;
        indices_[ni++] = nv++;
      }
    };
    auto quad = [&](const Axis &p, const Axis &q, const Axis &r, const Axis &t, uint16_t ink) {
      triangle(p, q, r, ink);
      triangle(r, t, p, ink);
    };
    // Stationary compass rose. A long red index points to magnetic north.
    for (int k = 0; k < 24; k++) {
      float t = k * .26179939f;
      Axis ray{sinf(t), 0, -cosf(t)}, side{cosf(t), 0, sinf(t)};
      float w = k % 6 ? .019f : .067f;
      Axis base = ray * .97f;
      triangle(base - side * w, base + side * w, ray * (k % 6 ? .87f : .73f),
               !k && a.compass ? 0xfa28
               : k % 6         ? 0x5571
                               : 0xad7d);
    }
    auto body = [&](float x, float y, float z) { return a.world({x, y, z}); };
    Axis p = body(-.32f, -.48f, .08f), q = body(.32f, -.48f, .08f);
    Axis r = body(.32f, .48f, .08f), t = body(-.32f, .48f, .08f), down = body(0, 0, -.16f);
    quad(p, q, r, t, 0x526f);
    quad(p + down, q + down, r + down, t + down, 0x2948);
    quad(p, q, q + down, p + down, 0x9c9b);
    quad(q, r, r + down, q + down, 0x8436);
    quad(r, t, t + down, r + down, 0xd4fc);
    quad(t, p, p + down, t + down, 0x8436);
    triangle(body(-.21f, .14f, .09f), body(.21f, .14f, .09f), body(0, .47f, .09f), 0xffff);
    quad(body(-.21f, -.32f, .09f), body(.21f, -.32f, .09f), body(.21f, .03f, .09f),
         body(-.21f, .03f, .09f), 0x19ac);
    auto arrow = [&](const Axis &origin, const Axis &v, uint16_t ink) {
      // Place the two vector origins in front of the instrument so a
      // negative rate never disappears behind its case.
      Axis x{.045f, 0, 0}, z{0, 0, .045f};
      quad(origin - x, origin - z, origin + x, origin + z, ink);
      float length = v.norm();
      if (length < .035f)
        return;
      Axis d = v.unit(), end = origin + d * std::min(length, .42f);
      Axis u = d.cross(fabsf(d.y) < .9f ? Axis{0, 1, 0} : Axis{1, 0, 0}).unit();
      Axis mid = end - d * std::min(.16f, length * .45f);
      for (Axis side : {u, d.cross(u)}) {
        Axis w = side * .023f;
        quad(origin - w, origin + w, mid + w, mid - w, ink);
        triangle(mid - side * .082f, mid + side * .082f, end, ink);
      }
    };
    arrow(Axis{-.75f, .13f, .92f}, a.world(data.accel) * .37f, 0x07ff);
    arrow(Axis{.75f, .13f, .92f}, a.world(data.rate) * .006f, 0xfd08);
    auto camera = Camera::looking(Vector(0, 2.8f, 3.6f), Vector(0, 0, 0));
    camera.field_of_view = .49f;
    renderer_.begin(camera);
    renderer_.draw(Mesh::of({vertices_.data(), nv}, {indices_.data(), ni}, {colors_.data(), nv}),
                   Frame{}, {.lit = false, .two_sided = true});
    present(s, [&a](const auto &canvas) {
      if (a.compass)
        display::draw_compass(canvas, a.heading);
    });
    s.depth_label(210, 30, 0x97ff, a.level_ok ? angles : "MOTION / TILT --");
    s.oled(hold ? "HOLD" : "IMU 3D", gravity, rate,
           !a.level_ok ? "MOTION"
           : a.compass ? "MAG EST"
                       : "CHECK MAG");
  }

  /// @brief Draw a quad per valid zone with gaps for missing returns.
  /// @param s Display accepting complete TFT rows and OLED text.
  /// @param mm Distances in millimetres.
  /// @param hold Mark a frozen sample.
  /// @param state Sensor fault to display, or nullptr when ready.
  /// @param status Status line for the OLED.
  template <typename Screen>
  void show(Screen &s, const Ranges &mm, bool hold, const char *state, const char *status) {
    using namespace espp::render3d;
    int near_mm = 65535, far_mm = 0, count = 0;
    for (int d : mm)
      if (d) {
        near_mm = std::min(near_mm, d);
        far_mm = std::max(far_mm, d);
        ++count;
      }
    if (!renderer_.is_valid())
      state = "NO MEMORY";
    if (!state && !count)
      state = "NO TARGET";
    char range[24], zones[20];
    snprintf(range, sizeof range, "%d-%d MM", near_mm, far_mm);
    snprintf(zones, sizeof zones, "%d/64 ZONES", count);
    s.depth_label(0, 30, 0x97ff, hold ? "DEPTH HOLD" : "DEPTH 8X8");
    if (state) {
      s.depth_label(30, 180, 0xff2a, state);
    } else {
      std::array<uint16_t, 64> map{};
      int n = 0;
      for (int i = 0; i < 64; ++i) {
        if (!mm[i])
          continue;
        auto ink = color(float(mm[i] - near_mm) / std::max(100, far_mm - near_mm));
        map[i] = ink;
        for (int j = 0; j < 4; ++j) {
          float x = tanf((i % 8 - 3.5f + (j & 1 ? .46f : -.46f)) * .09817477f);
          float y = tanf((3.5f - i / 8 + (j & 2 ? -.46f : .46f)) * .09817477f);
          float z = float(mm[i]) / far_mm;
          vertices_[4 * n + j].position = Vector(x * z, y * z, -z);
          colors_[4 * n + j] = ink;
        }
        int index = 6 * n;
        for (int k : {0, 2, 1, 1, 2, 3})
          indices_[index++] = 4 * n + k;
        ++n;
      }
      auto camera = Camera::looking(Vector(.46f, .36f, .86f), Vector(0, 0, -.80f));
      camera.field_of_view = .55f;
      renderer_.begin(camera);
      renderer_.draw(Mesh::of({vertices_.data(), size_t(n * 4)}, {indices_.data(), size_t(n * 6)},
                              {colors_.data(), size_t(n * 4)}),
                     Frame{}, {.lit = false, .two_sided = true});
      present(s, [&map](const auto &canvas) { display::draw_depth_map(canvas, map); });
    }
    s.depth_label(210, 30, 0xfd08, state ? "VL53L5CX" : range);
    s.oled("DEPTH 8X8", state ? state : zones, status, state ? "-- MM" : range);
  }
};
} // namespace scan
