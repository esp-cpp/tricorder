# Revision J · forward sensor installation

![Top edge of the assembled scanner](renders/flush.png)

Aim the USB end (+Y) at the subject. The camera looks through a recessed opening above and right of USB-C. An 8×8 range sensor looks through the smaller rectangular aperture. The radar looks through the left side of the same end wall. The original outer profile stays intact. The old Sensor head trial, head.py and separate study blend are historical alternatives. Omit them from this build.

[Blender assembly](mechanical/Tricorder.blend) · [Carrier schematic](electrical/Tricorder.kicad_sch) · [PCB](electrical/Tricorder.kicad_pcb) · [Driver](main/head.hpp)

![Inside the crown](renders/flush_inside.png)

## Dry fit before ordering a board

Print the [crown coupon and two production spacers](mechanical/FIT.md) at 100%. Dimensions below are in mm, referenced to the open Blender assembly. Disconnect power while fitting modules.

1. Fit the [XIAO ESP32-S3 Sense](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/) with its expansion board. Measure the installed stack, USB plug, camera connector, flex exit and lens projection. The model assumes a 14 × 14 × 1.8 camera end and Ø11.2 barrel. The flex path represents space reserved for a tail. Confirm the stock tail can reach the 12 mm lateral offset without twisting or creasing. An offset flex with matching contacts may be necessary.
2. Center the camera spacer at (12, 62.25, 22.5) against the inner wall using 0.2 adhesive. Allow 0.25 between spacer and camera board. Fit a matte black ring (14.9 OD, 12.84 ID, 0.56 thick) in the recess. The modeled lens sits about 0.5 behind the top edge. Check a grid at all four corners for clipping, focus, orientation and reflections before bonding.
3. Fit the [MoreSense MS58-3909S68U4-3V3-G-NLS-IIC](https://dl.espressif.com/AE/esp_iot_solution/MS58-3909S68U4-3V3-G-NLS-IIC%20Data%20Sheet%20V1.0.pdf) at (−19.2, 57, 19.5), long dimension horizontal, antenna toward +Y and components inward. The 5.6 deep frame plus 0.2 adhesive at each face gives 6 clearance to the 3.2 thick plastic wall. Keep metal, wiring, reflective foil and conductive paint out of the antenna opening. Confirm the actual antenna keepout and pad locations.
4. Install the [Pololu 3417 VL53L5CX](https://www.pololu.com/product/3417) to the right of the camera as viewed from the controls. Center the 17.8 × 12.7 board at (30, 60.4, 22.5), long dimension along X. Use two narrow nonconductive adhesive strips at the ends to set a 2.6 gap to the inside wall. Align both optical channels with the 13.8 × 10.8 opening. The camera and depth axes are parallel, 18 apart. Keep the path open and check for clipping or reflections on the [crown coupon](mechanical/fit/Crown%20Fascia.stl). Check [the carrier drawing](https://www.pololu.com/file/0J1873/vl53l5cx-carrier-dimension-diagram.pdf) and actual package center, board thickness and rear solder height before attaching the speaker. The Blender parts represent nominal envelopes.
5. Dry-fit the light board above the radar. The SHT31 moves to (19, 48) in plan and the amplifier tray to (16.9, 45.4). Check harness clearance with the speaker and fascia seated. Measure the 3.3 V rail and current with camera, Wi-Fi, displays and audio active together. Check standby current with the lid shut before battery use.

## Sensor retention

[![Rear view of the six orange keepers](renders/keeper-guide.png)](renders/keepers.png)

Install the boards from inside the removable fascia. The six orange pieces are **bonded L-shaped keepers**. The long legs sit outside the board edges. The short lips overlap the rear of the PCBs and limit movement away from the fascia. The spacer and edge adhesive locate each board and resist sliding along the lips. Removing a board requires releasing those bonds.

| Module | Print two | Where to bond the feet | Lip placement |
|---|---|---|---|
| Camera | [Camera keeper](mechanical/print/Camera%20keeper.stl) | Rear of the camera spacer | Left and right edges, centered vertically. Leave the bottom clear for the flex. |
| Radar | [Radar keeper](mechanical/print/Radar%20keeper.stl) | Rear of the open radar frame | Both short ends of the PCB. Keep the antenna face clear. |
| Depth | [ToF keeper](mechanical/print/ToF%20keeper.stl) | Inside wall above and below the aperture | Long edges, centered across the board. Check the top lip clears all solder joints. |

1. Start on the [coupon](mechanical/FIT.md). Print each keeper on its flat L-shaped end. The rear lip is 1 mm thick. Check the roughly 0.2 mm nominal gap behind each PCB. Measure the actual board, solder and adhesive stack before bonding.
2. Solder and insulate the leads while the boards are accessible. Dry-fit the optics, verify the image and check the flex bend. Disconnect power before adjusting the assembly.
3. Seat the spacers and boards as described above. Slide the keepers forward from the rear. Bond only the ends of the long legs to the substrates listed above using a nonconductive adhesive compatible with the print material. Allow about 0.15 mm bond thickness at the spacers and 0.2 mm at the wall. Keep adhesive away from optical surfaces and electrical contacts.
4. Allow the adhesive to cure fully. Check for play and strain on each cable when lifting the fascia. Confirm neither the speaker nor a wire presses on a lip. The printed geometry has been checked digitally. Adhesion, service clearance, vibration and drop resistance still need testing.

## Wiring

[![J12 radar and J13 ToF wire routes](renders/wiring-guide.png)](renders/harness.png)

Viewed from behind, the five J12 leads descend at the left edge of the carrier. The four J13 leads pass across the crown behind the camera, above the amplifier and below the vent board. Both are soldered looms. Secure the insulated portions near the carrier with strain relief and provide service slack without crossing the flex or optical and antenna openings.

| Signal | Blender color | J12 route, mm | J13 route, mm |
|---|---|---:|---:|
| Ground | Black | 40.5 | 72.2 |
| Supply | Red | 43.6 | 71.8 |
| SDA | Mint | 46.9 | 71.6 |
| SCL | Amber | 50.2 | 71.8 |
| OUT | Ivory | 53.7 | — |

These are nominal centerlines for 0.54 mm OD leads, excluding stripping, strain relief and service loops. The carrier ends follow KiCad pad coordinates. Module-side pads indicate routing space only. Match by signal name on the real breakout, verify the lead ratings and trim after a trial assembly. The [radar datasheet, section 5](https://dl.espressif.com/AE/esp_iot_solution/MS58-3909S68U4-3V3-G-NLS-IIC%20Data%20Sheet%20V1.0.pdf) gives VCC, GND, OUT, SDA, SCL on pads 1–5. **J12 pins 1–5 correspond to radar pads 2, 1, 4, 5, 3.**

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

J13 serves only the depth board. Connect **1 GND, 2 VIN (3.3 V), 3 SDA, 4 SCL** by signal name to the Pololu carrier. Leave the other breakout pins unconnected. Check the combined pull-ups on the shared 100 kHz bus and verify the new 7-bit address 0x29 alongside the radar at 0x28. Confirm the supply rail under load before using battery power.

## Depth view

The first visit loads sensor firmware over I²C. Allow several seconds at 100 kHz. During this upload, a lid-close request can wait for the sensor transaction sequence. [espp::Vl53l5cx](https://github.com/esp-cpp/espp/tree/d6fe6b025cfa7e5e72728d18c0f4ca4cb42fccd3/components/vl53l) requests 8×8 at 4 Hz. The measured display rate depends on transfer and rendering time. Leaving the view or closing the shield stops ranging and requests sensor sleep. The next visit wakes the sensor with its settings retained. Re-enter to retry after a connection error.

[DepthView](main/depth.hpp) uses the [web console](https://github.com/esp-cpp/espp/blob/d6fe6b025cfa7e5e72728d18c0f4ca4cb42fccd3/components/vl53l/web/vl53l5cx_console.html) distance palette and 45° angular grid. Each valid zone forms one tile at its axial depth. A tilted virtual camera shows separation between tiles. Blue indicates nearer surfaces and orange indicates farther ones within each frame. The closest and farthest valid ranges are shown in mm. Holes indicate missing readings. [render3d](https://github.com/esp-cpp/espp/tree/d6fe6b025cfa7e5e72728d18c0f4ca4cb42fccd3/components/render3d) renders five rows at a time.

Test a flat wall and then move a small target across each corner. Check axis rotation and mirroring against the camera before relying on alignment. Expect parallax at short distances. Use the overlay page below for combined readings.

![Simulated target against a sloped background](renders/depth.png)

## Camera overlay

![Overlay on the two QEMU displays](renders/overlay.png)

Select the sixth page with MODE or TRICRDR. **HOLD** freezes the image and depth values. The OLED reports the nearest visible return in mm and the number of in-frame returns out of 64. Red marks are under 400 mm, amber under 800 mm, green under 1500 mm and cyan at or beyond 1500 mm. Missing readings leave the camera visible. Loss of the camera clears the overlay. If a module fails to initialize, return to field and re-enter.

[Registration](main/registration.hpp) builds a 3D point for each valid zone center using the nominal 45° × 45° grid. [ST describes the reported distance as axial](https://community.st.com/mems-sensors-48/for-vl53l5cx-what-does-resultsdata-distance-mm-zonenum-exactly-mean-7106). The firmware rotates the point, adds the physical offset, divides by camera-space depth and projects it through the square preview's focal lengths and principal point. Marks outside the frame are discarded. Near points draw over far ones. The marks identify sample centers. Their radius is for visibility.

The default model assumes parallel optics, right/down/forward coordinates, a ToF origin 18 mm right and 3.6 mm behind the camera, and a centered 240 × 240 preview with an estimated 55° field in both directions. The setback is based on modeled front surfaces. Entrance pupils, distortion, grid orientation and actual crop must be checked on the installed modules. [XIAO Sense camera variants](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/) may differ. The ToF updates at a requested 4 Hz. Frames use the latest sample without hardware synchronization. Expect lag on moving objects and occlusion near edges.

### Bench calibration

1. Hold the scanner still. On the overlay or depth page, enable INTRSHP. In addition to SURVEY rows, USB prints TOF rows with 64 depths in native zone order, indexed 0–63. Zero denotes an invalid sample. Check orientation with an asymmetric target. [ST's zone diagram](https://www.st.com/resource/en/datasheet/vl53l5cx.pdf) shows how the receiver lens flips the array.
2. Move a small target across a near and a far plane. Find each zone center by sweeping across it and taking the midpoint of its response in both directions. Read the target center on the 240 × 240 camera image, relative to the top left. Do not use the rendered mark as your reference. Record a CSV with header `zone,mm,u,v`. Use at least eight observations, across both axes and several off-diagonal zones, at depths separated by a factor of at least 1.5.
3. Run `python tools/calibrate.py observations.csv` or add `--baseline 18 0 -3.6` with your measured right, down and forward offsets in mm. The helper fits focal lengths and principal point and tests eight grid orientations. It assumes parallel axes. Inspect the pixel residuals and validate with held-out points, including all four corners. Systematic errors may require lens correction or a measured 3D rotation.
4. Replace the `calibration` declaration in [head.hpp](main/head.hpp) with the printed declaration and rebuild the device. This leaves QEMU's nominal test rig unchanged. Test after final assembly and again after changing cameras.

## Operation and tests

MODE or TRICRDR cycles field → spectrum → presence → camera → depth → overlay. Presence shows recent samples after a 2.1 second settling interval. Camera uses [esp32-camera](https://github.com/espressif/esp32-camera) with JPEG buffers in octal PSRAM and a 240 × 240 RGB565 preview. HOLD freezes the image while radar status stays live on the OLED. INPUT records environmental data only. Images stay in volatile memory. The overlay runs the camera and ToF together with radar in standby. Closing the lid stops capture and ranging and requests radar standby. Check both modules again after wake. If initialization fails, return to field and re-enter the page.

[Run the QEMU console](sim/README.md) to test the shared renderer with simulated motion, distances, camera frames and missing sensors. Physical fit, radio performance, image quality and power draw remain unverified.

![Radar view](renders/radar.png)
![Camera view](renders/camera.png)
