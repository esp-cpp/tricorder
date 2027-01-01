# Tricorder · Survey 07

**[Launch the interactive tricorder](https://esp-cpp.github.io/tricorder/)** · [Controls and local builds](sim/README.md)

Try **TRANSPORT** (4), enable **SOUND**, then tap **ENERGIZE** (A) at pattern lock. Toggle **HOLODECK** (L) to try a fictional scan. Both screens run locally in your browser using the same C++ display code as the instrument.

A TNG-inspired field instrument for the [ESPP](https://github.com/esp-cpp/espp) ecosystem. Open the shield, move the scanner through a room and watch the light level, acceleration and strongest nearby 2.4 GHz Wi-Fi signal change. An SHT31 measures temperature and relative humidity at the front vents.

## Compact tricorder · P4D

[![The compact tricorder opens, separates into its two housings, circuit boards and battery, then reassembles and closes](renders/P4D-exploded-loop.webp)](renders/P4D-exploded-loop.mp4)

[Full-resolution video](renders/P4D-exploded-loop.mp4) · [Animated Blender scene](mechanical/compact/P4D/P4D%20loop.blend) · [Dry-fit guide and print beds](mechanical/compact/P4D/README.md)

The 76.2 mm wide shell keeps the XIAO ESP32-S3 Sense and the folding keypad. Two removable bridges keep the battery in its tray. A pair of keyed retainers holds the fuel-gauge board. The main board captures all four pieces without extra screws. The animation shows both screens using a frame from the browser simulator.

**Start with the [seven-piece retention trial](mechanical/compact/P4D/PolyLite%20PC/00d%20P4D%20retention%20trial.3mf)** before printing a full body. It uses about 11 g of PolyLite PC and needs no supports. Use plastic dummies until the pack, wiring and clearances have been verified on a physical build.

[Blender fit assembly](mechanical/compact/P4D/P4D.blend) · [Main board](mechanical/compact/P3/Main) · [Door board](mechanical/compact/P3/Door) · [Design checks](mechanical/compact/P4D/README.md#review-evidence)

## Earlier full-size hardware

<img src="renders/survey.png" width="390" align="right" alt="Open silver and graphite scanner with two live-data display mockups and a folding reference panel">

**Revision M** adds a [bolt-on IMU bridge and removable STEMMA QT cable](SENSORS.md#nine-axis-imu). Try the [three-piece IMU fit check](mechanical/draft/IMU%20trial.3mf) before printing a complete case.

[![Rev M J4 cable](renders/detail-inertial.png)](renders/assembly.mp4)

The instrument keeps the XIAO ESP32-S3 Sense and moves the expanders, passives and all 14 switches to the component side as SMD parts. The [board guide](mechanical/Board%20guide.pdf) shows both layouts. The [nine-axis IMU](SENSORS.md#nine-axis-imu) shares the existing J4 bus. [Try it in QEMU](sim/README.md) with **J** for sensor readings or **Q** for the [3D attitude view](SENSORS.md#3d-attitude-and-heading).

![Nine-axis test on both simulated displays](renders/imu.png)

![3D attitude on the simulated displays](renders/attitude.png)

The new [angled hinge](mechanical/FIT.md#rev-l-hinge-and-magnet-trials) raises the keypad 16° at full opening. Print the housing and shield together as a matched pair.

[![Open side profile](renders/side.png)](renders/assembly.mp4)

The Rev K fascia lets you replace the camera, radar or depth board separately. Each sensor sits in a printed pocket behind a removable two-screw plate. The fascia recesses the XIAO ESP32-S3 Sense camera above USB-C and fits an 8×8 time-of-flight sensor beside it. A 5.8 GHz motion radar sits behind the end wall. Aim the top edge at a target and press MODE to cycle through field, spectrum, presence, camera, depth, overlay, IMU, 3D attitude and four LCARS scans.

**[Science and Holodeck](sim/README.md#away-team)** share the same two-screen renderer on the S3 and QEMU. Try **1–4** in the simulator for Life Signs, Geology, Subspace and Transport. **L** switches between sensor interpretation and clearly marked fiction. On the handheld hold **ACPT** and tap **INPUT**.

[![Recessed camera and intact crown](renders/flush.png)](SENSORS.md)

[S3 board map and full-size templates](mechanical/Board%20guide.pdf) · [Dry assembly kit and print order](mechanical/DRAFT.md)

[Camera and display wiring](POWER.md) · [Printable diagrams](electrical/power/wiring.pdf) · [P4 touch prototype](POWER.md#proposed-p4-bench-instrument)

Watch the [Rev M assembly video with board, battery and hinge close-ups](renders/assembly.mp4), start with the [small fit prints](mechanical/FIT.md), or explore the [display tests](sim/README.md).

[![Firmware field page and OLED capture](renders/screens.png)](renders/screens.html)

**[Interactive ESPP QEMU simulator](sim/README.md)** · [Camera, depth and radar installation](SENSORS.md)

[![Forward-facing sensor layout](renders/sensor-stack.png)](renders/assembly.mp4)

Press **Y** in QEMU to test the [camera overlay](SENSORS.md#camera-overlay). On the instrument press MODE once after DEPTH. The dots show where the individual depth readings fall on the square preview. **HOLD** freezes the picture and ranges together.

![Camera and depth overlay in QEMU](renders/overlay.png)

[![Rear view with the nine leads installed](renders/wiring-guide.png)](SENSORS.md#sensor-retention)

The [depth page](main/depth.hpp) uses ESPP render3d to draw measured zones in 3D. The OLED shows the number of valid zones and their distance range. In QEMU, press **V** and enable **AUTO** to move a simulated target.

![Depth display from QEMU](renders/depth.png)

The Rev M electronics wake on opening and play the [opening chirp](main/boot.wav) once unless muted. Close the shield to darken both displays, silence the amplifier, stop Wi-Fi and enter light sleep. Your readings, page and volume stay in RAM. Powering on closed waits silently for the first opening. See the [Hall sensor and magnet installation](ASSEMBLY.md#magnetic-wake).

A MAX98357A drives an 8 Ω speaker behind the right grille. Listen to the [original sound preview](audio/preview.wav) or see the [audio installation and controls](audio/README.md).

**Use the Rev M main board and Rev L door board with the Rev K fascia and three Rev K keepers plus the Rev I audio cradle on the matching Rev L housing and flip shield. Rev E lacks the wake circuit.** The three former button pins now drive I²S. Pressing a button on a Rev D carrier could short an output to ground with this firmware. The Rev D folding board and cable remain compatible.

The instrument has eleven physical controls on the folding door and fourteen LED indicators across the two housings. A four-way solder-tab FFC carries 3.3 V and I²C between the hinge pins. Both displays remain on the main housing. Power comes from a protected 2000 mAh pack charged over USB-C.

[Door key map, LEDs and cable](PANEL.md) · [Door PCB](electrical/Door/Tricorder.kicad_pcb) · [Door schematic](electrical/Door/Tricorder.kicad_sch) · [Flex render](renders/link.png)

[Front](renders/front.png) · [Side](renders/side.png) · [Folded](renders/closed.png) · [Assembly changes](ASSEMBLY.md)

| Control | Action |
|---|---|
| MODE | Cycle field, spectrum, presence, camera, depth and overlay |
| HOLD | Freeze readings, presence history, camera image or depth map |
| RF | Stop or restart passive Wi-Fi scanning |
| Side slider | Connect the battery for portable use and charging |

**Digital prototype.** The CAD checks pass. Printing, charging, power consumption and operation on real hardware remain unverified. Screen values are examples. The modeled flex reaches a 1.9 mm bend radius. Qualify cable size and fatigue life before use.

* [Build guide, parts and wiring](ASSEMBLY.md)
* [Blender assembly](mechanical/Tricorder.blend) · [STLs](mechanical/print) · [decals](mechanical/decals.svg)
* [KiCad project](electrical/Tricorder.kicad_pro) · [schematic](electrical/Tricorder.kicad_sch) · [PCB](electrical/Tricorder.kicad_pcb)
* [Firmware](main) · [build status](https://github.com/esp-cpp/tricorder/actions/workflows/package_main.yml)

The XIAO ESP32-S3 Sense keeps native USB-C available for power, flashing and the serial console. One coax-fed antenna serves the integrated radio. The firmware uses passive Wi-Fi reception and does not associate, store SSIDs or send readings to a server. Leave the battery switch on to charge. USB can run the instrument with the switch off.

<br clear="right">

![Open profile showing the instrument bay and folding wedge](renders/profile.png)

The enclosure proportions and panel layout draw on the [Factory Entertainment Mark VII front](https://factoryent.com/cdn/shop/files/IMG_5493_5429fe91-01fb-4929-b77b-793af5e2d60a.png?v=1721488091&width=1100) and [side reference](https://factoryent.com/cdn/shop/files/IMG_5496.png?v=1721161186&width=1100). The printed shell is sized around the working electronics. All renderings and model geometry here were generated in Blender.

## P3 compact boards

[![P3 display stack, environmental sensors and proposed harness routing](sim/web/boards/installed.jpg)](https://esp-cpp.github.io/tricorder/#boards)

[Open assembly](sim/web/boards/inside.jpg) · [Pointing edge](sim/web/boards/sensors.jpg) · [XIAO Sense and IMU wiring](sim/web/boards/wiring.jpg) · [Battery bay](sim/web/boards/battery.jpg)

The assembly views combine the routed boards with simplified modules and simulator screen captures. The cable paths are proposed and still need a physical fit check. The views below show the two boards separately.

[View the 3D board gallery](https://esp-cpp.github.io/tricorder/#boards) · [Main underside](sim/web/boards/main-bottom.png) · [Door underside](sim/web/boards/door-bottom.png)

| Main carrier · 60.96 × 105.41 mm | Flip-down keypad · 68.58 × 63.50 mm |
|:---:|:---:|
| [![P3 carrier with three switches, three I/O expanders and the hinge socket](sim/web/boards/main-top.png)](sim/web/boards/main-top.png) | [![P3 door with eleven switches, two I/O expanders and the hinge socket](sim/web/boards/door-top.png)](sim/web/boards/door-top.png) |

The P3 prototype links J10 on the carrier to J1 on the door with a four-conductor flex cable. The two board-only renders use simplified ZIF sockets and omit the XIAO Sense, remote modules, wiring and enclosure. The boards are shown at different scales.

## Door controls

Use **INPUT** to capture a reading, **POOL** to review it and **FWD / RVS** to browse. **I / E** select two eight-record RAM banks. **ERASE** removes a recalled entry. **ACPT** exits review or acknowledges an alert. **INTRSHP** switches USB logging to CSV, **TRICRDR** changes pages and **EMRG** flashes a local alert with a short warning sound.

Hold **ACPT**, then tap **TRICRDR** to play the demo, **FWD / RVS** to adjust volume or **POOL** to toggle the scan sound. [espp::Audio](main/sound.hpp) streams embedded WAV files to the amplifier.

<img src="renders/audio.png" width="450" alt="Amplifier, printed cradle and side-facing speaker">

<img src="renders/link.png" width="450" alt="Four-way flex between the boards, covers removed">

## Firmware

Based on [esp-cpp/template at 8f72d4b](https://github.com/esp-cpp/template/tree/8f72d4bd66831e8170d9c480a8fa85e6bed66ac4). From an activated ESP-IDF v6.1 shell in the repository root, replace PORT with the XIAO serial port. ESP-IDF Component Manager installs espp automatically. Rev M uses a 6 MiB factory app on 8 MB flash. Regenerate any old sdkconfig with set-target and flash the partition table with the app. Leave microSD empty.

~~~sh
python -m pip install -r requirements.txt
idf.py -B build/device set-target esp32s3
idf.py -B build/device build
idf.py -B build/device -p PORT flash monitor
~~~

### Managing espp dependencies

The firmware and QEMU guest share [one graphics manifest](components/tricorder_graphics/idf_component.yml). Component Manager pins [LCARS, render2d and dirty_regions](https://github.com/esp-cpp/espp/commit/b94cda85d4edc0505ed475b0f2fbb2c527c16e33) to the [configurable font revision](https://github.com/esp-cpp/espp/pull/1072) until compatible registry packages ship. The LCARS frame, [readouts](main/typography.hpp) and door display use [Antonio](fonts/antonio/OFL.txt) rendered by render2d. The [glyph tables](main/antonio.hpp) are compiled into all three targets. The OLED fits each line to 128 pixels. The [page table](main/navigation.hpp) defines page order and ACPT. [ScanDisplay](main/scan_display.hpp) supplies the indexed theme, sensor graphics and camera composition. Released components, including `render3d`, come from the registry. The [browser build](sim/README.md) verifies the same seven packages against both lockfiles.

Once both packages are published, remove the override and give both direct dependencies compatible registry version ranges. Run `idf.py -B build/device reconfigure` and `idf.py -C sim reconfigure` with the ESP32-S3 target selected. Commit the two refreshed lockfiles together after running the [display tests](sim/README.md#portable-tests).

### Firmware API documentation

Run `doxygen Doxyfile` from the repository root and open `build/docs/html/index.html`. The generated reference covers sensor acquisition, the shared screen and input code, the hardware drivers and the simulator adapters. The [display guide](sim/README.md#portable-tests) includes the host test commands and instructions for trying a different render2d revision without changing the firmware dependencies.

[espp::Task](main/main.cpp) runs a nominal 1 Hz sampling loop. espp::I2c connects the sensors, fuel gauge, status display and five I/O expanders and espp::Logger mirrors readings to USB Serial/JTAG. A separate FreeRTOS task scans Wi-Fi and waits ten seconds between scans. The [display driver](main/panels.hpp) streams RGB565 rows over SPI and writes monochrome pages over I²C. The OLED shows pack voltage, estimated charge and control status even during HOLD. At 15% or below the gauge reads LOW. Dashes mean no valid sample. Restart after connecting modules.

## Reproduce the design checks

Use Blender 5.3 and KiCad 10. Run the electrical generator with KiCad's bundled Python and pcbnew. Generators overwrite their corresponding CAD files, so commit manual edits first.

~~~sh
blender --background --python-exit-code 1 --python mechanical/build.py
blender --background mechanical/Tricorder.blend --python-exit-code 1 --python mechanical/fit.py
python mechanical/board_map.py  # KiCad Python
blender --background mechanical/Tricorder.blend --python-exit-code 1 --python mechanical/dry_fit.py
python mechanical/check.py
python mechanical/trial_plate.py
blender --background mechanical/Tricorder.blend --python-exit-code 1 --python mechanical/check_draft.py
blender --background mechanical/Tricorder.blend --python-exit-code 1 --python mechanical/service.py
python mechanical/flex.py
python mechanical/hall.py
python mechanical/retention.py
python electrical/build.py
python electrical/build.py --door
python tests/interconnect.py
python tests/smd.py
kicad-cli sch erc --exit-code-violations electrical/Door/Tricorder.kicad_sch
kicad-cli pcb drc --schematic-parity --exit-code-violations electrical/Door/Tricorder.kicad_pcb
kicad-cli sch erc --exit-code-violations electrical/Tricorder.kicad_sch
kicad-cli pcb drc --schematic-parity --exit-code-violations electrical/Tricorder.kicad_pcb
clang++ -std=c++20 -Wall -Werror tests/attitude.cpp -o build/attitude
./build/attitude
clang++ -std=c++20 -Wall -Werror tests/registration.cpp -o build/registration
./build/registration
python tests/calibrate.py
clang++ -std=c++20 -Wall -Werror tests/measurements.cpp -o measurements
./measurements
clang++ -std=c++20 -Wall -Werror tests/door.cpp -o door
./door
clang++ -std=c++20 -Wall -Werror tests/lid.cpp -o lid
./lid
clang++ -std=c++20 -Wall -Werror tests/audio.cpp -o audio_test
./audio_test main/*.wav
~~~

The Blender generator checks positive volume, manifold edges and leaf interference at 1° intervals. The STL test welds matching coordinates and verifies opposite edge pairs and connectivity. KiCad checks the passive module breakout wiring. It cannot verify module pin order, voltage compatibility, mechanical envelopes or supply headroom.

Independent fan project. The [MIT license](LICENSE) covers original project files and adapted generator code from [Tab5 Gamepad](https://github.com/finger563/tab5-gamepad/tree/e1c5f65). Third-party names and marks belong to their owners.
