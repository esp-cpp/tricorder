# Tricorder · Survey 07

<img src="renders/survey.png" width="390" align="right" alt="Open silver and graphite scanner with two live-data display mockups and a folding reference panel">

A TNG-inspired field instrument for the [ESPP](https://github.com/esp-cpp/espp) ecosystem. Open the shield, move the scanner through a room and watch the light level, acceleration and strongest nearby 2.4 GHz Wi-Fi signal change. An SHT31 measures temperature and relative humidity at the front vents.

**Revision C** follows the TR-580 Mark VII profile. The main display sits in a low instrument bay. A 45° face carries the OLED up to the rounded sensor head. The thick lower door folds into that bay on two short pins, leaving the sensor ports exposed. The Rev B electronics, protected 2000 mAh pack, USB-C charger and three tactile keys carry over.

[Front](renders/front.png) · [Side](renders/side.png) · [Folded](renders/closed.png) · [Assembly changes](ASSEMBLY.md)

| Control | Action |
|---|---|
| MODE | Switch between the environment and radio/power pages |
| HOLD | Freeze or resume environmental and motion readings |
| RF | Stop or restart passive Wi-Fi scanning |
| Side slider | Connect the battery for portable use and charging |

**Digital prototype.** The firmware builds and the CAD checks pass. Printing, charging, power consumption and operation on real hardware remain unverified. Screen values are examples. The small colored markings and inside cover artwork are decorative.

* [Build guide, parts and wiring](ASSEMBLY.md)
* [Blender assembly](mechanical/Tricorder.blend) · [STLs](mechanical/print) · [decals](mechanical/decals.svg)
* [KiCad project](electrical/Tricorder.kicad_pro) · [schematic](electrical/Tricorder.kicad_sch) · [PCB](electrical/Tricorder.kicad_pcb)
* [Firmware](main) · [build status](https://github.com/esp-cpp/tricorder/actions/workflows/package_main.yml)

The XIAO ESP32-S3 keeps native USB-C available for power, flashing and the serial console. One coax-fed antenna serves the integrated radio. The firmware uses passive Wi-Fi reception and does not associate, store SSIDs or send readings to a server. Leave the battery switch on to charge. USB can run the instrument with the switch off.

<br clear="right">

![Open profile showing the instrument bay and folding wedge](renders/profile.png)

The enclosure proportions and panel layout draw on the [Factory Entertainment Mark VII front](https://factoryent.com/cdn/shop/files/IMG_5493_5429fe91-01fb-4929-b77b-793af5e2d60a.png?v=1721488091&width=1100) and [side reference](https://factoryent.com/cdn/shop/files/IMG_5496.png?v=1721161186&width=1100). The printed shell is sized around the working electronics. All renderings and model geometry here were generated in Blender.

## Firmware

Based on [esp-cpp/template at 8f72d4b](https://github.com/esp-cpp/template/tree/8f72d4bd66831e8170d9c480a8fa85e6bed66ac4). From an activated ESP-IDF v6.1 shell in the repository root, replace PORT with the XIAO serial port.

~~~sh
idf.py set-target esp32s3
idf.py build
idf.py -p PORT flash monitor
~~~

[espp::Task](main/main.cpp) runs a nominal 1 Hz sampling loop. espp::I2c connects five peripherals and espp::Logger mirrors readings to USB Serial/JTAG. A separate FreeRTOS task scans Wi-Fi and waits ten seconds between scans. The [display driver](main/panels.hpp) streams RGB565 rows over SPI and writes monochrome pages over I²C. The OLED shows pack voltage, estimated charge and radio status even during HOLD. At 15% or below the gauge reads LOW. Dashes mean no valid sample. Restart after connecting modules.

## Reproduce the design checks

Use Blender 5.3 and KiCad 10. Run the electrical generator with KiCad's bundled Python and pcbnew. Generators overwrite their corresponding CAD files, so commit manual edits first.

~~~sh
blender --background --python-exit-code 1 --python mechanical/build.py
python mechanical/check.py
python electrical/build.py
kicad-cli sch erc --exit-code-violations electrical/Tricorder.kicad_sch
kicad-cli pcb drc --schematic-parity --exit-code-violations electrical/Tricorder.kicad_pcb
clang++ -std=c++20 -Wall -Werror tests/measurements.cpp -o measurements
./measurements
~~~

The Blender generator checks positive volume, manifold edges and leaf interference at 1° intervals. The STL test welds matching coordinates and verifies opposite edge pairs and connectivity. KiCad checks the passive module breakout wiring. It cannot verify module pin order, voltage compatibility, mechanical envelopes or supply headroom.

Independent fan project. The [MIT license](LICENSE) covers original project files and adapted generator code from [Tab5 Gamepad](https://github.com/finger563/tab5-gamepad/tree/e1c5f65). Third-party names and marks belong to their owners.
