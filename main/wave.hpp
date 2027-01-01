/// @file wave.hpp
/// @brief Read embedded PCM samples without allocating audio buffers.
#pragma once

#include <cstddef>
#include <cstdint>

namespace survey {
/// @brief Borrowed little-endian mono sample data from an embedded WAV file.
struct Pcm {
  const uint8_t *p{};
  size_t bytes{};
};

/// @brief Read an unaligned little-endian word.
inline uint32_t le32(const uint8_t *p) {
  return p[0] | (p[1] << 8) | (p[2] << 16) | (uint32_t(p[3]) << 24);
}
/// @brief Validate mono 24 kHz signed 16-bit PCM and skip optional RIFF chunks.
///
/// PCM format 1, mono, 16-bit, 24 kHz. Skip optional RIFF metadata.
inline Pcm parse_wave(const uint8_t *p, size_t n) {
  if (!p || n < 12 || le32(p) != 0x46464952 || le32(p + 8) != 0x45564157 || le32(p + 4) > n - 8)
    return {};
  n = le32(p + 4) + 8;
  bool format_ok = false;
  for (size_t i = 12; i <= n && n - i >= 8;) {
    auto tag = le32(p + i), count = le32(p + i + 4);
    i += 8;
    if (count > n - i)
      return {};
    if (tag == 0x20746d66)
      format_ok = count >= 16 && le32(p + i) == 0x00010001 && le32(p + i + 4) == 24000 &&
                  le32(p + i + 8) == 48000 && le32(p + i + 12) == 0x00100002;
    if (tag == 0x61746164 && format_ok && !(count & 1))
      return {p + i, count};
    i += count;
    if (i == n)
      break;
    i += count & 1;
  }
  return {};
}
/// @brief Duplicate mono samples into interleaved stereo frames and advance the clip.
inline size_t stereo(Pcm &clip, int16_t *out, size_t frames) {
  size_t used = 0;
  while (used < frames && clip.bytes >= 2) {
    int16_t v = static_cast<int16_t>(clip.p[0] | clip.p[1] << 8);
    out[2 * used] = out[2 * used + 1] = v;
    clip.p += 2;
    clip.bytes -= 2;
    used++;
  }
  return used;
}
} // namespace survey
