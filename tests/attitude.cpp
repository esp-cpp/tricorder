#include "../main/attitude.hpp"
#include <cassert>
#include <initializer_list>

int main() {
  using namespace scan;
  // All headings with simultaneous pitch, roll and a large vertical field.
  for (Axis up : {Axis{0, 0, 1}, Axis{.3f, .4f, .8660254f}, Axis{-.6f, 0, .8f}}) {
    Axis right = Axis{0, 1, 0}.cross(up).unit();
    Axis forward = up.cross(right);
    for (int deg = 0; deg < 360; ++deg) {
      float t = deg * .01745329252f;
      Axis north = forward * cosf(t) - right * sinf(t);
      Attitude result({up, {}, north * 25 - up * 41});
      assert(result.compass && result.heading == deg);
      assert((result.world(up) - Axis{0, 1, 0}).norm() < .001f);
      assert((result.world(north) - Axis{0, 0, -1}).norm() < .001f);
    }
  }
  assert(Attitude({{0, .5f, .8660254f}, {}, {0, 25, -10}}).pitch == 30);
  assert(Attitude({{-.5f, 0, .8660254f}, {}, {0, 25, -10}}).roll == 30);
  for (auto data : {Inertial{{0, 1, 0}, {}, {30, 0, 0}}, Inertial{{0, 0, 1}, {}, {0, 0, 30}},
                    Inertial{{0, 0, 1}, {}, {130, 0, 0}}, Inertial{{}, {}, {}}}) {
    Attitude result(data);
    assert(!result.compass && std::isfinite(result.world({1, 0, 0}).x));
  }
  assert((align_field({1, 2, 3}) - Axis{1, -2, -3}).norm() == 0);
}
