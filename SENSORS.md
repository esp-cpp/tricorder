# Revision H · forward sensor installation

![Top edge of the assembled scanner](renders/flush.png)

Aim the USB end (+Y) at the subject. The camera looks through a recessed opening above and right of USB-C. The radar looks through the left side of the same end wall. The original outer profile stays intact. The old Sensor head trial, head.py and separate study blend are historical alternatives. Omit them from this build.

[Blender assembly](mechanical/Tricorder.blend) · [Carrier schematic](electrical/Tricorder.kicad_sch) · [PCB](electrical/Tricorder.kicad_pcb) · [Driver](main/head.hpp)

![Inside the crown](renders/flush_inside.png)

## Dry fit before ordering a board

Print the [crown coupon and two production spacers](mechanical/FIT.md) at 100%. Dimensions below are in mm, referenced to the open Blender assembly. Disconnect power while fitting modules.

1. Fit the [XIAO ESP32-S3 Sense](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/) with its expansion board. Measure the installed stack, USB plug, camera connector, flex exit and lens projection. The model assumes a 14 × 14 × 1.8 camera end and Ø11.2 barrel. The flex path represents space reserved for a tail. Confirm the stock tail can reach the 12 mm lateral offset without twisting or creasing. An offset flex with matching contacts may be necessary.
2. Center the camera spacer at (12, 62.25, 22.5) against the inner wall using 0.2 adhesive. Allow 0.25 between spacer and camera board. Fit a matte black ring (14.9 OD, 12.84 ID, 0.56 thick) in the recess. The modeled lens sits about 0.5 behind the top edge. Check a grid at all four corners for clipping, focus, orientation and reflections before bonding.
3. Fit the [MoreSense MS58-3909S68U4-3V3-G-NLS-IIC](https://dl.espressif.com/AE/esp_iot_solution/MS58-3909S68U4-3V3-G-NLS-IIC%20Data%20Sheet%20V1.0.pdf) at (−19.2, 57, 19.5), long dimension horizontal, antenna toward +Y and components inward. The 5.6 deep frame plus 0.2 adhesive at each face gives 6 clearance to the 3.2 thick plastic wall. Keep metal, wiring, reflective foil and conductive paint out of the antenna opening. Confirm the actual antenna keepout and pad locations.
4. Dry-fit the light board above the radar. The SHT31 moves to (19, 48) in plan and the amplifier tray to (16.9, 45.4). Check harness clearance with the speaker and fascia seated. Measure the 3.3 V rail and current with camera, Wi-Fi, displays and audio active together. Check standby current with the lid shut before battery use.

## Wiring

U1 uses the Sense camera socket directly. The carrier only exposes the XIAO headers. Camera SCCB uses I²C controller 1 on SDA40/SCL39. XCLK is GPIO10, PCLK 13, VSYNC 38, HREF 47 and D0 through D7 are 15, 17, 18, 16, 14, 12, 11, 48. **Leave microSD empty.** The firmware drives CS21 high and reuses shared pins for the display and amplifier.

J12 is a soldered harness. Match signals to the radar markings before applying power. The numbering here belongs to the carrier.

| J12 | Signal | Destination |
|---|---|---|
| 1 | Ground | GND |
| 2 | V33 | 3.3 V supply with 100 nF at module |
| 3 | SDA | GPIO5, bus 0 |
| 4 | SCL | GPIO6, bus 0 |
| 5 | RAD_OUT | Active high via R18 (1 kΩ) to U6 P0 |

U6 is a PCF8574N at 0x22. C8 and C9 are 100 nF bypass capacitors. [espp::At581x](https://github.com/esp-cpp/espp/tree/v1.6.0/components/at581x) configures the radar at 0x28. Confirm both addresses, OUT polarity and idle level. A broken OUT lead can look like continuous motion because P0 is weakly pulled high. Check detection with the scanner stationary, then move the scanner in an empty room to characterize false alarms. Motion alone cannot identify people or reliably detect a still occupant.

## Operation and tests

MODE or TRICRDR cycles field → spectrum → presence → camera. Presence shows recent samples after a 2.1 second settling interval. Camera uses [esp32-camera](https://github.com/espressif/esp32-camera) with JPEG buffers in octal PSRAM and a 240 × 240 RGB565 preview. HOLD freezes the image while radar status stays live on the OLED. INPUT records environmental data only. Images stay in volatile memory. Leaving both sensor pages or closing the lid stops capture and requests radar standby. Check both modules again after wake. If initialization fails, return to field and re-enter the page.

[Run the QEMU console](sim/README.md) to test the shared renderer with simulated motion, camera frames and missing sensors. Physical fit, radio performance, image quality and power draw remain unverified.

![Radar view](renders/radar.png)
![Camera view](renders/camera.png)
