#include "../main/oled_cache.hpp"
#include <cassert>
#include <cstdio>

int main() {
  scan::OledCache cache;
  uint8_t row[129] = {0x40};
  int index = 0, writes = 0, fail = -1;
  auto put = [&](const uint8_t *p, size_t n) {
    if (n == 7) {
      assert(p[0] == 0 && p[1] == 0x21 && p[2] == 0 && p[3] == 127 && p[4] == 0x22);
      assert(p[5] == index && p[6] == index);
    } else
      assert(n == 129 && !std::memcmp(row, p, n));
    return ++writes != fail;
  };
  for (int frame = 0; frame < 2; frame++)
    for (index = 0; index < 8; index++)
      assert(cache.send(index, row, put));
  assert(writes == 16);
  index = 6;
  row[128] = 1;
  fail = 18;
  assert(!cache.send(index, row, put));
  assert(cache.send(index, row, put) && writes == 20);
  assert(cache.send(index, row, put) && writes == 20);
  index = 2;
  fail = 21;
  assert(!cache.send(index, row, put) && writes == 21);
  assert(cache.send(index, row, put) && writes == 23);
  cache.invalidate();
  assert(cache.send(index, row, put) && writes == 25);
  assert(!cache.send(8, row, put));
  puts("OLED cache passed: initial frame, identical frame, sparse updates, retries and wake");
}
