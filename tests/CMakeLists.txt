cmake_minimum_required(VERSION 3.20)
project(tricorder_tests LANGUAGES CXX)
enable_testing()
if(MSVC)
    add_compile_options(/utf-8)
    add_compile_definitions(_USE_MATH_DEFINES _CRT_SECURE_NO_WARNINGS)
endif()

# Use the packages already resolved by Component Manager. No checkout of espp is required.
set(root "${CMAKE_CURRENT_SOURCE_DIR}/..")
foreach(dir sim/managed_components managed_components sim/build/web-components)
    if(EXISTS "${root}/${dir}/espp__lcars/include/lcars.hpp")
        set(packages "${root}/${dir}")
        break()
    endif()
endforeach()
if(NOT packages)
    message(FATAL_ERROR "Build the firmware, guest or browser first to resolve espp.")
endif()

# Optional test against an in-development render2d without changing either IDF lockfile.
set(RENDER2D_DIR "${packages}/espp__render2d" CACHE PATH "render2d component under test")
set(dirty "${packages}/espp__dirty_regions")
add_library(graphics STATIC "${dirty}/src/dirty_regions.cpp" "${RENDER2D_DIR}/src/render2d.cpp")
target_compile_features(graphics PUBLIC cxx_std_20)
target_include_directories(graphics PUBLIC
    "${dirty}/include" "${RENDER2D_DIR}/include" "${packages}/espp__lcars/include"
    "${packages}/espp__collision/include" "${packages}/espp__math/include"
    "${packages}/espp__format/include" "${packages}/espp__format/detail/fmt/include"
)

function(add_tricorder_test name)
    set(target "${name}_test")
    add_executable(${target} "${name}.cpp")
    target_compile_features(${target} PRIVATE cxx_std_20)
    if(MSVC)
        target_compile_options(${target} PRIVATE /UNDEBUG)
    else()
        target_compile_options(${target} PRIVATE -UNDEBUG -Wall -Werror)
    endif()
    add_test(NAME ${name} COMMAND ${target} ${ARGN})
endfunction()

foreach(name attitude door lid measurements oled_cache registration transport)
    add_tricorder_test(${name})
endforeach()
file(GLOB clips CONFIGURE_DEPENDS "${root}/main/*.wav")
add_tricorder_test(audio ${clips})
add_tricorder_test(ui --check)
target_link_libraries(ui_test PRIVATE graphics)
foreach(name graphics display)
    add_tricorder_test(${name})
    target_link_libraries(${name}_test PRIVATE graphics)
endforeach()
