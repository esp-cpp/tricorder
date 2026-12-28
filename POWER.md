# Displays, wiring and battery power

[Five printable sheets](electrical/power/wiring.pdf) · [P4 bench harness in KiCad](electrical/power/P4-harness.kicad_sch) · [Wire list](electrical/power/p4-harness.csv) · [Editable load assumptions](electrical/power/loads.csv)

**Keep the XIAO for the current enclosure. Prototype the P4 on USB before designing another enclosure.** These are two mutually exclusive configurations. The firmware target in this repository is still ESP32-S3. The P4 harness is a proposed bench setup with no P4 application image yet.

## Why the camera leaves room for two screens

[![Three independent display and camera paths](electrical/power/page-1.png)](electrical/power/wiring.pdf)

The [Sense expansion connector](https://wiki.seeedstudio.com/xiao_esp32s3_pin_multiplexing/) carries a parallel camera bus and separate camera control pair. The side pads carry the TFT's SPI bus and the OLED's I²C bus. No camera lanes go into the display sockets. The S3 receives a JPEG, decodes to RGB565, adds the viewfinder and projected range marks, and writes rows to the TFT. The OLED receives monochrome status text. The Sense microSD socket shares GPIO7/8/9 with TFT and audio, so it must stay empty. Firmware drives its GPIO21 chip select high. See [capture](main/head.hpp), [screen transport](main/panels.hpp) and [the actual board](electrical/Tricorder.kicad_pcb).

Wire J5 and J1 by **signal name** to the selected modules. A generic ST7789 module may use SDA for MOSI and SCL for SPI clock. They are not the I²C signals in that case. J11 drives a buffered enable only. A raw backlight needs its own current control and driver. Do not apply backlight current to GPIO3. The OLED, gauges and keys share one 100 kHz controller. The camera control pair uses the other.

The S3 now remembers the last eight successfully transmitted SSD1306 pages. Identical frames issue zero OLED transfers, saving at least 92.9 ms of data clocks per unchanged redraw. Each changed page explicitly selects its own window. Failed pages retry and wake invalidates the cache. A full refresh costs a little more than before. TFT transfer alone still needs 57.6 ms at 16 MHz, before JPEG decode, command overhead and scheduling. This is a bus calculation, not a measured frame rate.

## Rev L power (same harness as Rev I)

[![Battery, gauge, master switch and rail](electrical/power/page-2.png)](electrical/power/wiring.pdf)

The [gauge JST sockets are parallel](https://learn.adafruit.com/adafruit-max17048-lipoly-liion-fuel-gauge-and-battery-monitor/pinouts). The switch interrupts the positive battery connection to the XIAO, including charging. It does not isolate the gauge from the pack or stop USB operation. Leave U1.14 unconnected and use the [XIAO USB-C and battery pads](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/). There is no dedicated external-load converter on this PCB. Qualify the exact XIAO regulator and charger at low cell voltage and while running on USB. Do not parallel a second 3.3 V source on this board. If measurements exceed available current, the compact carrier needs a revision with isolated peripheral power, controlled sequencing and a rated load-sharing charger.

## Proposed P4 bench instrument

Use the **[Waveshare ESP32-P4-WIFI6-Touch-LCD-4.3](https://docs.waveshare.com/ESP32-P4-WIFI6-Touch-LCD-4.3)** with the vendor-matched OV5647 camera and cable. The [3.5-inch sibling](https://docs.waveshare.com/ESP32-P4-WIFI6-Touch-LCD-3.5) has CSI but uses an SPI LCD. Its DSI pads do not drive its supplied screen. Check revision markings against [the 4.3-inch schematic](https://files.waveshare.com/wiki/ESP32-P4-WIFI6-Touch-LCD-4.3/ESP32-P4-WIFI6-Touch-LCD-4.3-schematic.pdf) before applying this pin map.

[![Onboard power architecture](electrical/power/page-3.png)](electrical/power/wiring.pdf)

* **Board only first.** Use the USB TO UART power/programming connector, one source, battery disconnected. Test the vendor demo with the supplied DSI panel, touch and CSI camera. Never substitute the parallel XIAO camera or assume compatibility from an FPC contact count. The board's J1 is CSI. The carrier's J1 is the status OLED.
* **External bus.** GPIO7/8 already connect camera control, touch and audio. GPIO3/4 on J3 are proposed for the second controller to keep the PCF8574s and long harness off that bus. GPIO5 reads the Hall line. These pins avoid the [P4 boot straps](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32p4/schematic-checklist-esp32p4.html#strapping-pins). Verify pin mux and wake from the intended light-sleep state with the exact board support package.
* **Power sequencing.** J3 pins 1 and 3 expose VCC_5V upstream of the Core_5V switch. Leave them open. U2 takes Core_5V to ESP_3V3. Its 3 A schematic label covers all loads on the regulator and does not guarantee spare header current. Use J3.2 only after confirming headroom, voltage drop and shutdown behavior. No additional supply may drive the carrier. Keep both boards on a common ground.
* **Audio and battery.** Use the onboard codec, amplifier and vendor speaker for this trial. Do not connect either bridged speaker output to another amplifier or ground. Use J2 only for a verified compatible protected pack. The RTC connector is unrelated. The diagram shows a battery boost, switched rail and separate charger. Measure battery current in both directions and verify termination under load. GPIO20 reads the board's nominal 200 kΩ / 100 kΩ divider. This gives voltage after ADC calibration, not a fuel gauge percentage.

[![Five-wire P4 bench adapter](electrical/power/page-4.png)](electrical/power/P4-harness.kicad_sch)

With all power removed, use an unpopulated U1 footprint or remove the XIAO completely. Omit carrier J5, J6, J7–9, J11, U4 and LS1 connections. J10 still goes straight through to door J1. Keep U5, J1–4, J12, J13, expanders and indicators. U3 P7 is unused. Verify combined pull-ups before fitting R1/R2. Use short insulated leads and strain relief. Confirm pin numbering from the actual connector side, especially the 2×20 header. Wire colors are suggestions. Verify continuity and absence of shorts with power off.

| P4 J3 pin | Function | Empty Rev L U1 pad |
|---:|---|---:|
| 2 | Switched 3V3 | 12 |
| 5 | Ground | 13 |
| 12 | GPIO3 / SDA | 5 |
| 14 | GPIO4 / SCL | 6 |
| 11 | GPIO5 / LID_OPEN | 3 |

### Firmware split for a P4 port

Start with the matched Waveshare panel and camera initialization, then bring up ESPP input, audio and sensor tasks. Retain a separate OLED status view. Give the P4 display task ownership of DSI scanout and touch. Queue the newest timestamped CSI frame, drop obsolete frames and compose range data only within an accepted skew. Double buffering 480 × 800 RGB565 takes 1,536,000 bytes before camera buffers. Recalibrate for the new camera, crop, rotation and baseline. Use a separate 100 kHz ESPP I²C instance for the harness. Update the P4 backlight through the board's display driver on lid changes. The old direct J11 route is absent.

The C6 is already connected via SDIO and has separate programming pads. Begin with compatible [ESP-Hosted MCU](https://github.com/espressif/esp-hosted-mcu) host and slave versions. Keep display, sensors and local UI functional with the radio offline. A custom C6 image could own scan scheduling and send compact results, but must preserve the SDIO transport and agree on protocol version, timeout and reset handling. Save the working C6 firmware and verify the separate UART boot procedure before replacing it. No custom radio firmware is required for the first prototype.

### Fit decision

The [dimension drawing](https://docs.waveshare.com/assets/images/ESP32-P4-WIFI6-Touch-LCD-4.3-2-fcd5fe9becbef3a55d4a7bd83ce205f3.webp) gives a 66.8 × 114.4 mm portrait assembly, 60 × 102.5 mm PCB and 56.96 × 94.4 mm visible area. The current 88 × 126 mm outer body leaves just 11.6 mm total length outside the glass before walls, camera, OLED and hinge. The flat 30 × 30 opening and sloped crown cannot accept it. A P4 handheld needs a new front, port access, battery stack, sensor positions and revised fold clearance. Preserve the TNG silhouette by evaluating a longer body or a smaller matched DSI panel before altering Rev K.

## Load limits and validation

[![Current and runtime sizing](electrical/power/page-5.png)](electrical/power/loads.csv)

Only the [Pololu ToF 100 mA / 150 mA figures](https://www.pololu.com/product/3417/specs) are taken from a module specification in the load table. All other loads and conversion efficiencies are design assumptions, including the entire P4 board baseline. Stress deliberately combines peaks. The active scenario is a sizing example, not a prediction of battery life. The S3 calculation approximates linear supply current while in regulation. The P4 model adds the external rail load divided by 90% buck efficiency to the board's 5 V demand, then divides total watts by 85% boost efficiency and cell voltage. Battery charging is a separate USB load.

The [existing 2 Ah pack](https://www.adafruit.com/product/2011) has a [linked LP-803860 specification](https://cdn-shop.adafruit.com/datasheets/LiIon2000mAh37V.pdf) listing 1C continuous discharge, or 2 A. Confirm the actual part and protection circuit. The P4 stress case requires about 2.44 A at 3.2 V. **Do not approve this pack for the P4 from these estimates.** At 3.2 V and assumed boost efficiency the 2 A limit corresponds to 1.09 A on the 5 V system. A provisional 20% reserve would target at most 0.87 A there, subject to tighter limits elsewhere. Reduce brightness, audio output and overlapping activity or qualify a higher-current pack, connector and charger. Capacity alone is insufficient. Verify actual charge current at J2 against the exact cell specification and thermal limits. Do not splice the existing JST PH plug directly onto the MX1.25 board connector.

### Bring-up record

Record board revision, firmware versions, ambient temperature, input limit, rail minima, sustained and peak currents, and reset reasons for each stage. Leave the cell disconnected through step 4.

1. Inspect cold continuity, power-to-ground resistance and header orientation. Check the empty harness against the CSV. Test the bare host on current-limited USB power.
2. Check J3.2 with the P4 on and off, then add carrier logic, Hall and OLED. Verify 0x20–22, 0x24–25 and 0x3C. Check GPIO5 in both lid positions.
3. Add J2–4 on the carrier, radar and depth one at a time with power removed between changes. Check 0x44, 0x23, 0x69 (legacy LIS3DH 0x18), 0x28 and 0x29. Measure the 4554 in operation and sleep. The shared 10/20 mA sensor estimate includes the IMU provisionally. Scope SDA/SCL at both ends while moving the door. Check for stuck lines, missed presses and excessive pull-up current.
4. Run maximum intended backlight, camera, cold ToF upload, overlay, radio and audio together. Scope 5 V, J3.2 and J13.2. Verify each load stays within its specified voltage and temperature limits. Check shutdown during capture and sensor faults. Retest on a rated battery simulator before a cell.
5. Only after confirming the charger, connector, protection and cell ratings, test battery operation, USB insertion/removal, charge termination and closed current. A source-only bench supply must not absorb charging current. Use suitable source/sink equipment for simulated charging.

### Regenerate and check

Run from the repository root. Use KiCad 10 Python for the final test. Diagram generation needs ReportLab and PyMuPDF. The harness schematic depicts selected contacts only and is excluded from PCB manufacture.

~~~sh
python electrical/power/harness.py
python electrical/power/budget.py
python electrical/power/diagrams.py
kicad-cli sch erc --exit-code-violations -o build/p4-erc.rpt electrical/power/P4-harness.kicad_sch
kicad-cli sch export netlist --format kicadxml -o build/p4.xml electrical/power/P4-harness.kicad_sch
python tests/power.py build/p4.xml
~~~
