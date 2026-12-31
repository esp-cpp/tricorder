/// @file sound.hpp
/// @brief Queue feedback cues for the I2S amplifier.
#pragma once

#include <algorithm>
#include <atomic>
#include <iterator>

#include "audio.hpp"
#include "freertos/queue.h"

#include "wave.hpp"

namespace fx {
/// @brief Indices of embedded audio clips in playback order.
enum Cue : uint8_t { Boot, Tick, Save, Back, Alarm, Scan, Playback, Transport };
#define ASSET(name)                                                                                \
  extern const uint8_t name##_start[] asm("_binary_" #name "_wav_start");                          \
  extern const uint8_t name##_end[] asm("_binary_" #name "_wav_end");
ASSET(boot)
ASSET(tick)
ASSET(save)
ASSET(back)
ASSET(alarm)
ASSET(scan)
ASSET(playback)
ASSET(transport)
#undef ASSET
#define FILE_DATA(name)                                                                            \
  survey::parse_wave(name##_start, uintptr_t(name##_end) - uintptr_t(name##_start))
inline const survey::Pcm clips[] = {FILE_DATA(boot),     FILE_DATA(tick),     FILE_DATA(save),
                                    FILE_DATA(back),     FILE_DATA(alarm),    FILE_DATA(scan),
                                    FILE_DATA(playback), FILE_DATA(transport)};
#undef FILE_DATA
inline QueueHandle_t requests = nullptr;
inline std::atomic<int> volume{20};
inline std::atomic<bool> busy{false}, scanning{true};
inline std::atomic<bool> suspended{false};

/// @brief Return whether playback is available, awake and audible.
inline bool powered() { return requests && !suspended.load() && volume.load() > 0; }

/// @brief Request feedback without blocking the UI.
inline void cue(Cue sound) {
  if (powered() && (sound != Scan || (!busy.load() && !uxQueueMessagesWaiting(requests))))
    xQueueOverwrite(requests, &sound);
}
/// @brief Consume queued clips and stream stereo I2S frames.
inline void worker(void *ptr) {
  auto &audio = *static_cast<espp::Audio *>(ptr);
  Cue sound;
  int16_t block[400 * 2];
  while (true) {
    if (xQueueReceive(requests, &sound, portMAX_DELAY) != pdTRUE)
      continue;
    busy = true;
    audio.clear();
    audio.volume(float(volume.load()));
    auto clip = clips[sound];
    while (clip.bytes && powered() && !uxQueueMessagesWaiting(requests)) {
      size_t bytes = survey::stereo(clip, block, 400) * 4;
      auto *src = reinterpret_cast<const uint8_t *>(block);
      while (bytes && powered() && !uxQueueMessagesWaiting(requests)) {
        size_t sent = audio.play(src, bytes);
        bytes -= sent;
        src += sent;
        if (bytes)
          vTaskDelay(1);
      }
    }
    if (!powered())
      audio.clear();
    busy = false;
  }
}
/// @brief Prepare the audio queue and playback task.
inline bool init() {
  espp::Audio::Config config{};
  config.app.sample_rate = 24000;
  config.app.playback_buffer_size = 4800;
  config.hardware.pins.bclk = GPIO_NUM_8;
  config.hardware.pins.ws = GPIO_NUM_44;
  config.hardware.pins.dout = GPIO_NUM_43;
  config.volume = 20;
  static espp::Audio audio(config);
  if (std::any_of(std::begin(clips), std::end(clips), [](const auto &clip) { return !clip.bytes; }))
    return false;
  if (!audio.initialize())
    return false;
  requests = xQueueCreate(1, sizeof(Cue));
  if (!requests)
    return false;
  if (xTaskCreate(worker, "Sound", 5120, &audio, 4, nullptr) != pdPASS) {
    vQueueDelete(requests);
    requests = nullptr;
    return false;
  }
  return true;
}
} // namespace fx
