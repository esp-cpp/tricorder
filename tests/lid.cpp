#include "../main/lid.hpp"
#include <assert.h>

int main() {
  using survey::Lid;
  Lid lid{.closed = true}; // boot with the magnet present
  unsigned sleeps = 0, openings = 0;
  auto feed = [&](bool high, unsigned samples) {
    while (samples--)
      if (lid.update(high)) {
        assert(lid.closed != high);
        if (lid.closed)
          ++sleeps;
        else
          ++openings;
      }
  };
  feed(false, 500);
  feed(true, Lid::kOpenSamples - 1);
  feed(false, 1);
  assert(lid.closed && !openings);
  feed(true, Lid::kOpenSamples);
  feed(true, 500);
  assert(!lid.closed && openings == 1);
  for (int i = 0; i < 20; ++i) {
    feed(false, Lid::kCloseSamples - 1);
    feed(true, 1);
  }
  assert(!lid.closed && !sleeps && openings == 1);
  for (unsigned i = 1; i <= 100; ++i) {
    feed(false, Lid::kCloseSamples);
    assert(lid.closed && sleeps == i);
    feed(true, Lid::kOpenSamples);
    assert(!lid.closed && openings == i + 1);
  }
}
