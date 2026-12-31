#include "../main/survey_scan.hpp"
#include <cassert>
int main() {
  scan::ScanFrame f;
  f.advance(scan::Page::Transport, false);
  f.camera = true;
  f.rate = 2;
  std::array<uint16_t, 64> ranges{};
  // Two separate near clusters with the same depth must not merge.
  ranges[24] = ranges[31] = 540;
  for (int i = 0; i < 10; i++)
    f.measure(ranges, true, true);
  assert(f.target_x < 70 && !f.aimed() && !f.acquired());
  ranges[24] = 0;
  f.measure(ranges, true, true);
  assert(f.target_x > 170 && !f.acquired());
  ranges.fill(0);
  ranges[27] = ranges[28] = ranges[35] = ranges[36] = 540;
  f.measure(ranges, true, true);
  for (int i = 0; i < 12; i++)
    f.measure(ranges, true, false);
  assert(f.stable == 0 && f.aimed());
  for (int i = 0; i < 8; i++) {
    f.advance(scan::Page::Transport, false);
    f.measure(ranges, true, true);
    assert(f.acquired() == (i == 7));
  }
  assert(f.locked_at == f.tick);
  f.rate = 20;
  f.measure(ranges, true, false);
  assert(!f.acquired());
  f.rate = 1;
  ranges.fill(0);
  f.measure(ranges, true, true);
  assert(!f.center && !f.zones && !f.acquired());
  // Projections behind the camera must not create targets.
  auto cal = scan::kOptics;
  cal.tz = -900;
  ranges[27] = 540;
  f.measure(ranges, true, true, cal);
  assert(!f.center && !f.acquired());
}
