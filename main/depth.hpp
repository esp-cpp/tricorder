#pragma once
#include "attitude.hpp"
#include "render2d_instruments.hpp"
#include "render3d.hpp"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>

namespace scan {
using Ranges = std::array<uint16_t, 64>;
class DepthView {
  // One quad per measured zone, so holes and sharp depth edges remain open.
  using Vertex = espp::render3d::Vertex;
  espp::render3d::Renderer renderer{{.width = 240,
                                     .height = 180,
                                     .strip_height = 5,
                                     .max_vertices = 256,
                                     .max_triangles = 160,
                                     .max_meshes = 1,
                                     .background = 0x0843,
                                     .swap_bytes = true}};
  std::array<Vertex, 256> vertices{};
  std::array<uint16_t, 256> colors{};
  std::array<uint16_t, 384> indices{};
  std::array<uint16_t, 1200> pixels{}, depths{};

  // render3d delivers wire-order strips. Convert only the HUD pixels.
  auto hud(int first) {
    return espp::render2d::Raster(espp::render2d::Rect{0, first, 240, 5},
                                  [this, first](int x, int y, int count, uint16_t ink) {
                                    std::fill_n(pixels.data() + (y - first) * 240 + x, count,
                                                __builtin_bswap16(ink));
                                  });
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
  // Reuse the depth surface buffers. The two views are mutually exclusive.
  template <class Screen> void attitude(Screen &s, Inertial data, bool valid, bool hold) {
    using namespace espp::render3d;
    Attitude a(data);
    if (!valid || !renderer.is_valid()) {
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
    auto triangle = [&](Axis p, Axis q, Axis r, uint16_t ink) {
      for (Axis v : {p, q, r}) {
        vertices[nv].position = Vector(v.x, v.y, v.z);
        colors[nv] = ink;
        indices[ni++] = nv++;
      }
    };
    auto quad = [&](Axis p, Axis q, Axis r, Axis t, uint16_t ink) {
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
    auto arrow = [&](Axis origin, Axis v, uint16_t ink) {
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
    renderer.begin(camera);
    renderer.draw(Mesh::of({vertices.data(), nv}, {indices.data(), ni}, {colors.data(), nv}),
                  Frame{}, {.lit = false, .two_sided = true});
    s.window(30, 180);
    for (size_t strip = 0; strip < renderer.strips(); ++strip) {
      renderer.render(strip, pixels, depths);
      if (a.compass && strip < 8)
        espp::render2d::instruments::Compass{.center = {219, 20}, .radius = 15}.draw(
            hud(int(strip) * 5), a.heading * .017453293f, {0x0843, 0x5557, 0x97ff, 0xfa28});
      for (int y = 0; y < 5; ++y)
        s.line(30 + strip * 5 + y, pixels.data() + 240 * y);
    }
    s.depth_label(210, 30, 0x97ff, a.level_ok ? angles : "MOTION / TILT --");
    s.oled(hold ? "HOLD" : "IMU 3D", gravity, rate,
           !a.level_ok ? "MOTION"
           : a.compass ? "MAG EST"
                       : "CHECK MAG");
  }

  template <class Screen>
  void show(Screen &s, const Ranges &mm, bool hold, const char *state, const char *status) {
    using namespace espp::render3d;
    int near_mm = 65535, far_mm = 0, count = 0;
    for (int d : mm)
      if (d) {
        near_mm = std::min(near_mm, d);
        far_mm = std::max(far_mm, d);
        ++count;
      }
    if (!renderer.is_valid())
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
          vertices[4 * n + j].position = Vector(x * z, y * z, -z);
          colors[4 * n + j] = ink;
        }
        int index = 6 * n;
        for (int k : {0, 2, 1, 1, 2, 3})
          indices[index++] = 4 * n + k;
        ++n;
      }
      auto camera = Camera::looking(Vector(.46f, .36f, .86f), Vector(0, 0, -.80f));
      camera.field_of_view = .55f;
      renderer.begin(camera);
      renderer.draw(Mesh::of({vertices.data(), size_t(n * 4)}, {indices.data(), size_t(n * 6)},
                             {colors.data(), size_t(n * 4)}),
                    Frame{}, {.lit = false, .two_sided = true});
      s.window(30, 180);
      for (size_t strip = 0; strip < renderer.strips(); ++strip) {
        renderer.render(strip, pixels, depths);
        if (strip < 8) {
          auto layer = hud(int(strip) * 5);
          espp::render2d::widgets::Panel{.bounds = {200, 2, 38, 38}, .radius = 3, .border = 1}.draw(
              layer, 0x5557);
          espp::render2d::instruments::Heatmap{.bounds = {203, 5, 32, 32}}.draw(layer, map);
        }
        for (int y = 0; y < 5; ++y)
          s.line(30 + strip * 5 + y, pixels.data() + 240 * y);
      }
    }
    s.depth_label(210, 30, 0xfd08, state ? "VL53L5CX" : range);
    s.oled("DEPTH 8X8", state ? state : zones, status, state ? "-- MM" : range);
  }
};
} // namespace scan
