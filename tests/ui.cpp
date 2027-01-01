#include <cstring>

#include "../sim/main/preview.hpp"
#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#endif
static uint16_t image[240][400];
int main(int argc, char **) {
#ifdef _WIN32
  _setmode(_fileno(stdout), _O_BINARY);
#endif
  scan::Transfers transfers;
  Preview screen(
      [](int x, int y, const uint16_t *data, int width) {
        assert(x >= 0 && x + width <= 400 && y >= 0 && y < 240);
        memcpy(image[y] + x, data, width * 2);
      },
      transfers);
  for (int step = 0; step < 5; ++step) {
    screen.scene(step);
    assert(image[0][0] == 0xfcb1 && image[36][0] == 0xff2a);
    unsigned lit = 0;
    for (int y = 88; y < 152; y++)
      for (int x = 256; x < 384; x++)
        lit += image[y][x] != 0;
    assert(lit > 100);
    if (argc == 1 && fwrite(image, 1, sizeof image, stdout) != sizeof image)
      return 1;
  }
}
