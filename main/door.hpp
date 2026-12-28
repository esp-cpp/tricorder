#pragma once
#include "controls.hpp"
#include "survey_scan.hpp"
#include <chrono>
#include <stdint.h>
namespace survey {
inline uint32_t beam_clock() {
  using namespace std::chrono;
  return uint32_t(duration_cast<milliseconds>(steady_clock::now().time_since_epoch()).count());
}
// Physical order matches SW1..11 on the door. Active-low PCF8574 ports.
enum Action {
  Accept,
  Pool,
  Stream,
  Tricorder,
  Alert,
  Forward,
  Input,
  Reverse,
  Erase,
  Internal,
  External,
  Count
};
inline unsigned pressed(uint8_t a, uint8_t b) {
  return ~(unsigned(a) | (unsigned(b) << 8)) & ((1u << Count) - 1);
}
struct Reading {
  char temp[20] = "-- C", humidity[20] = "-- % RH", light[20] = "-- LX", axes[24] = "-- -- --",
       rf[20] = "-- DBM";
  scan::ScanFrame frame{};
};
struct Library {
  Reading saved[8]{};
  unsigned size = 0, cursor = 0;
  void append(const Reading &reading) {
    if (size == 8) {
      for (unsigned i = 1; i < size; i++)
        saved[i - 1] = saved[i];
      --size;
    }
    cursor = size;
    saved[size++] = reading;
  }
  void remove() {
    if (!size)
      return;
    for (unsigned i = cursor + 1; i < size; i++)
      saved[i - 1] = saved[i];
    --size;
    if (cursor && cursor == size)
      --cursor;
  }
};
struct Panel {
  Library banks[2]{};
  Reading live{};
  unsigned selected = 0;
  bool reviewing = false, alert = false, streaming = false;
  const char *message = "READY";
  // A live lock may be held, but a recalled record never authorizes a transport.
  static constexpr uint32_t duration = 4000;
  bool beaming = false;
  uint32_t beam_start = 0;
  bool energize(scan::Page page, bool holo, uint32_t now) {
    if (beaming || reviewing || alert || page != scan::Page::Transport || live.frame.page != page ||
        live.frame.holo != holo || !live.frame.acquired())
      return false;
    beaming = true;
    beam_start = now;
    message = "ENERGIZE";
    return true;
  }
  void finish_beam(bool aborted) {
    if (!beaming)
      return;
    beaming = false;
    live.frame = {};
    message = aborted ? "ABORT" : "COMPLETE";
  }
  uint32_t beam_time(uint32_t now) {
    if (!beaming)
      return 0;
    uint32_t elapsed = now - beam_start;
    if (elapsed >= duration) {
      finish_beam(false);
      return 0;
    }
    return elapsed + 1; // zero means idle
  }
  Library &bank() { return banks[selected]; }
  const Reading &shown() { return reviewing ? bank().saved[bank().cursor] : live; }
  // Return true to request a page change.
  bool act(Action key) {
    auto &b = bank();
    switch (key) {
    case Accept:
      alert = false;
      reviewing = false;
      message = "LIVE";
      break;
    case Pool:
      reviewing = b.size != 0;
      if (reviewing)
        b.cursor = b.size - 1;
      message = reviewing ? "RECALL" : "EMPTY";
      break;
    case Stream:
      streaming = !streaming;
      message = streaming ? "USB ON" : "USB OFF";
      break;
    case Tricorder:
      message = "PAGE";
      return true;
    case Alert:
      alert = !alert;
      message = alert ? "ALERT" : "CLEARED";
      break;
    case Forward:
    case Reverse:
      if (!b.size) {
        message = "EMPTY";
        break;
      }
      b.cursor = reviewing ? (b.cursor + (key == Forward ? 1 : b.size - 1)) % b.size
                           : (key == Forward ? 0 : b.size - 1);
      reviewing = true;
      message = key == Forward ? "NEXT" : "PREV";
      break;
    case Input:
      b.append(live);
      reviewing = false;
      message = "SAVED";
      break;
    case Erase:
      if (!reviewing) {
        message = "USE POOL";
        break;
      }
      b.remove();
      reviewing = b.size != 0;
      message = "ERASED";
      break;
    case Internal:
    case External:
      selected = key == External;
      reviewing = false;
      message = selected ? "BANK E" : "BANK I";
      break;
    default:
      break;
    }
    return false;
  }
};
struct Lamps {
  uint8_t main, crown, door;
};
inline Lamps lights(bool alt, bool hold, bool radio, bool review, bool alert, bool stream, bool low,
                    bool beat) {
  // P0..3 channel, P4..6 MODE/HOLD/RF, P7 power.
  unsigned channel = alert ? 3 : review ? 2 : alt ? 1 : 0;
  return {uint8_t(~(1u << channel | alt << 4 | hold << 5 | radio << 6 | 128u)),
          uint8_t(~((low || alert) | (!low && !alert) << 1 | beat << 2 | stream << 3)),
          uint8_t(~((alert && beat) << 3 | (stream || review) << 4))};
}
} // namespace survey
