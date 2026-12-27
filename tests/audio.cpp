#include "../main/wave.hpp"
#include <assert.h>
#include <stdio.h>
int main(int argc, char **argv) {
  assert(argc > 1);
  for (int i = 1; i < argc; i++) {
    static uint8_t buf[1000000];
#ifdef _MSC_VER
    FILE *file = nullptr;
    if (fopen_s(&file, argv[i], "rb"))
      return 1;
#else
    FILE *file = fopen(argv[i], "rb");
#endif
    assert(file);
    size_t n = fread(buf, 1, sizeof buf, file);
    fclose(file);
    auto clip = survey::parse_wave(buf, n);
    assert(clip.bytes > 0);
    const size_t size = clip.bytes;
    size_t frames = 0;
    int16_t block[800];
    while (clip.bytes) {
      auto count = survey::stereo(clip, block, 400);
      assert(count > 0 && count <= 400);
      for (size_t j = 0; j < count; j++)
        assert(block[2 * j] == block[2 * j + 1]);
      frames += count;
    }
    assert(frames * 2 == size);
    assert(!survey::parse_wave(buf, n - 1).bytes);
    buf[22] = 2;
    assert(!survey::parse_wave(buf, n).bytes);
    printf("%s: %zu frames\n", argv[i], frames);
  }
}
