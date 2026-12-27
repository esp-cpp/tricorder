#pragma once
#include <stdint.h>
namespace survey {
inline bool valid(const uint8_t *p) {
  uint8_t crc = 0xff;
  for (int i = 0; i < 2; i++) {
    crc ^= p[i];
    for (int b = 0; b < 8; b++)
      crc = (crc << 1) ^ ((crc & 128) ? 0x31 : 0);
  }
  return crc == p[2];
}
inline int word(const uint8_t *p) { return p[0] * 256 + p[1]; }
inline int mg(const uint8_t *p) { return static_cast<int16_t>(p[1] * 256 + p[0]) / 16; }
inline double temperature(const uint8_t *data) { return -45. + 175. * word(data) / 65535; }
inline double humidity(const uint8_t *data) { return 100. * word(data) / 65535; }
inline double light(const uint8_t *data) { return word(data) / 1.2; }
} // namespace survey
