#include "../main/registration.hpp"
#include <cassert>

int main() {
  using namespace scan;
  Registration c;
  auto a = c.project(27, 254), b = c.project(27, 1804);
  // Near (250.4 mm) and distant (1800.4 mm) planes require different shifts.
  assert(std::abs(a.u - 124.58f) < .1f);
  assert(std::abs(b.u - 110.46f) < .1f);
  assert(a.u - b.u > 14 && a.u - b.u < 14.3f);
  assert(c.project(0, 1000).z == c.project(27, 1000).z);
  assert(c.project(0, 2).z == 0);
  c.tx = c.tz = 0;
  auto left = c.project(0, 500), right = c.project(7, 500);
  assert(std::abs(left.u + right.u - 239) < .01f);
  c.turns = 1;
  assert(c.project(0, 500).u == right.u);
  c.turns = 0;
  c.mirror = true;
  assert(c.project(0, 500).u == right.u);
  c.horizontal = 20;
  assert(c.project(0, 500).u < right.u);
  c = {};
  c.rotation = {0, -1, 0, 1, 0, 0, 0, 0, 1};
  assert(c.project(0, 500).u > 120 && c.project(0, 500).v < 120);
  Overlay o;
  std::array<uint16_t, 64> mm{};
  o.prepare(mm, nullptr);
  assert(o.count == 0);
  mm[63] = 50;
  o.prepare(mm, nullptr);
  assert(o.count == 0);
  mm.fill(500);
  o.prepare(mm, nullptr);
  assert(o.count == 64);
  o.prepare(mm, "NO TOF");
  assert(o.count == 0);
  // A near return occludes a distant one at the same projected point.
  c = {};
  c.fx = c.fy = 1;
  c.tx = 0;
  mm[0] = 250;
  mm[1] = 1800;
  o.prepare(mm, nullptr, c);
  uint16_t row[242]{};
  o.line(119, row + 1);
  assert(row[120] == 0xfa46 && !row[0] && !row[241]);
}
