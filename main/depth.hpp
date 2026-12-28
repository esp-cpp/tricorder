#pragma once
#include "render3d.hpp"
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
      int n = 0;
      for (int i = 0; i < 64; ++i) {
        if (!mm[i])
          continue;
        auto ink = color(float(mm[i] - near_mm) / std::max(100, far_mm - near_mm));
        for (int j = 0; j < 4; ++j) {
          float x = tanf((i % 8 - 3.5f + (j & 1 ? .46f : -.46f)) * .09817477f);
          float y = tanf((3.5f - i / 8 + (j & 2 ? -.46f : .46f)) * .09817477f);
          float z = float(mm[i]) / far_mm / sqrtf(1 + x * x + y * y);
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
        for (int y = 0; y < 5; ++y)
          s.line(30 + strip * 5 + y, pixels.data() + 240 * y);
      }
    }
    s.depth_label(210, 30, 0xfd08, state ? "VL53L5CX" : range);
    s.oled("DEPTH 8X8", state ? state : zones, status, state ? "-- MM" : range);
  }
};
} // namespace scan
