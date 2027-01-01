#include "../main/door.hpp"
#include <assert.h>
using namespace survey;
int main() {
  for (unsigned i = 0; i < Count; i++) {
    unsigned mask = 1u << i;
    assert(pressed(~mask, (~mask >> 8) & 7) == mask);
  }
  assert(!pressed(255, 7));
  Panel p;
  p.act(Pool);
  assert(!p.reviewing);
  for (int i = 0; i < 10; i++) {
    p.live.temp[0] = '0' + i;
    p.act(Input);
  }
  assert(p.bank().size == 8);
  p.act(Pool);
  assert(p.shown().temp[0] == '9');
  p.act(Forward);
  assert(p.shown().temp[0] == '2');
  p.act(Erase);
  assert(p.shown().temp[0] == '3');
  p.act(Reverse);
  assert(p.shown().temp[0] == '9');
  p.act(External);
  assert(!p.reviewing && !p.bank().size);
  p.act(Input);
  p.act(Erase);
  assert(p.bank().size == 1);
  p.act(Pool);
  p.act(Erase);
  assert(!p.bank().size && !p.reviewing);
  p.act(Internal);
  assert(p.bank().size == 7);
  p.act(Stream);
  assert(p.streaming);
  const bool advance = p.act(Tricorder);
  assert(advance);
  p.act(Alert);
  assert(p.alert);
  p.act(Accept);
  assert(!p.alert && !p.reviewing);
  for (int i = 0; i < 256; i++) {
    auto leds = lights(i & 1, i & 2, i & 4, i & 8, i & 16, i & 32, i & 64, i & 128);
    assert((leds.door & 7) == 7 && !(leds.main & 128));
    assert(bool(leds.door & 8) == !((i & 16) && (i & 128)));
  }
}
