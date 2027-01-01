/// @file navigation.hpp
/// @brief Share page order and action bindings across the tricorder and its simulators.
#pragma once

#include <iterator>

#include "lcars.hpp"

#include "antonio.hpp"
#include "display.hpp"
#include "survey_scan.hpp"

namespace scan {
/// @brief Requests produced by the TFT. The door controller validates live state before acting.
enum class Request { Transport };
/// @brief The tricorder's typed LCARS display.
using Screen = espp::lcars::Display<Page, Request>;

/// @brief Physical page order. Only the survey pages use the LCARS frame.
inline constexpr Screen::Page kPages[] = {
    {Page::Field, "FIELD"},       {Page::Spectrum, "SPECTRUM"},
    {Page::Presence, "PRESENCE"}, {Page::Camera, "CAMERA"},
    {Page::Depth, "DEPTH"},       {Page::Overlay, "OVERLAY"},
    {Page::Inertial, "INERTIAL"}, {Page::Attitude, "ATTITUDE"},
    {Page::Life, "LIFE SIGNS"},   {Page::Geology, "GEOSCAN"},
    {Page::Subspace, "SUBSPACE"}, {Page::Transport, "TRANSPORT", "ACPT", Request::Transport}};
static_assert(std::size(kPages) == static_cast<size_t>(Page::Count));

/// @brief Configure a display with physical navigation buttons and a caller-supplied palette.
constexpr Screen make_screen(espp::lcars::Theme theme = {}) {
  return Screen({.width = display::kWidth,
                 .height = display::kHeight,
                 .pages = kPages,
                 .theme = theme,
                 .navigation = false,
                 .font = antonio::kFont16});
}
/// @brief Copy this initial state when routing an input snapshot.
inline constexpr auto kNavigation = make_screen();
static_assert(kNavigation.is_valid());

/// @brief Advance from a snapshot of the selected page without sharing mutable UI state between
/// tasks.
inline Page next(Page page) {
  auto screen = kNavigation;
  if (screen.select(page))
    screen.press(espp::lcars::Key::Next);
  return screen.current()->id;
}

/// @brief A recalled lock must never present a transport button.
inline espp::lcars::Visibility availability(const ScanFrame &frame, bool recall) {
  return !recall && frame.acquired() ? espp::lcars::Visibility::Enabled
                                     : espp::lcars::Visibility::Hidden;
}

/// @brief Dispatch ACPT against the selected page and the latest live scan.
inline bool requests_transport(Page page, const ScanFrame &live, bool reviewing) {
  auto screen = kNavigation;
  return page == live.page && screen.select(page) &&
         screen.press(espp::lcars::Key::Activate, {.action = availability(live, reviewing)}) ==
             Request::Transport;
}
} // namespace scan
