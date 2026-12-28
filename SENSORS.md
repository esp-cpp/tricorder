# Revision K · forward sensor installation

![Top edge of the assembled scanner](renders/flush.png)

Aim the USB end (+Y) at the subject. The camera looks through a recessed opening above and right of USB-C. An 8×8 range sensor looks through the smaller rectangular aperture. The radar looks through the left side of the same end wall. The original outer profile stays intact. The old Sensor head trial, head.py and separate study blend are historical alternatives. Omit them from this build.

[Blender assembly](mechanical/Tricorder.blend) · [Carrier schematic](electrical/Tricorder.kicad_sch) · [PCB](electrical/Tricorder.kicad_pcb) · [Driver](main/head.hpp)

![Inside the crown](renders/flush_inside.png)

## Dry fit before ordering a board

Print the [crown coupon, dummy boards and plates](mechanical/FIT.md) at 100%. Dimensions below are in mm, referenced to the open Blender assembly. Disconnect power while fitting modules.

1. Fit the [XIAO ESP32-S3 Sense](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/) with its expansion board. Measure the installed stack, USB plug, camera connector, flex exit and lens projection. The model assumes a 14 × 14 × 1.8 camera end and Ø11.2 barrel. The flex path represents space reserved for a tail. Confirm the stock tail can reach the 12 mm lateral offset without twisting or creasing. An offset flex with matching contacts may be necessary.
2. Place the camera board at (12, 59.75, 22.5) in the printed pocket. If it stays seated by friction, fit a cosmetic matte black ring (14.9 OD, 12.84 ID, 0.56 thick) in the recess. The modeled lens sits about 0.5 behind the top edge. Check a grid at all four corners for clipping, focus, orientation and reflections before tightening.
3. Fit the [MoreSense MS58-3909S68U4-3V3-G-NLS-IIC](https://dl.espressif.com/AE/esp_iot_solution/MS58-3909S68U4-3V3-G-NLS-IIC%20Data%20Sheet%20V1.0.pdf) at (−19.2, 57, 19.5), long dimension horizontal, antenna toward +Y and components inward. The integral seat leaves 6 clearance to the 3.2 thick plastic wall. Keep metal, wiring, reflective foil and conductive paint out of the antenna opening. Confirm the actual antenna keepout and pad locations.
4. Install the [Pololu 3417 VL53L5CX](https://www.pololu.com/product/3417) to the right of the camera as viewed from the controls. Center the 17.8 × 12.7 board at (30, 60.4, 22.5), long dimension along X. The printed shoulders set a 2.6 gap to the inside wall. Align both optical channels with the 13.8 × 10.8 opening. The camera and depth axes are parallel, 18 apart. Keep the path open and check for clipping or reflections on the [crown coupon](mechanical/fit/Crown%20Fascia.stl). Check [the carrier drawing](https://www.pololu.com/file/0J1873/vl53l5cx-carrier-dimension-diagram.pdf) and actual package center, board thickness and rear solder height before attaching the speaker. The Blender parts represent nominal envelopes.
5. Dry-fit the light board above the radar. The SHT31 moves to (19, 48) in plan and the amplifier tray to (16.9, 45.4). Check harness clearance with the speaker and fascia seated. Measure the 3.3 V rail and current with camera, Wi-Fi, displays and audio active together. Check standby current with the lid shut before battery use.

## Sensor retention

[![Three removable plates and six screw heads](renders/keeper-guide.png)](renders/keepers.png)

The Rev K fascia has three integral seats. Each module slides in from the rear and is captured by a separate 1.6 mm plate. No glue, loose spacers or holes through the electronics are needed. The fasteners face inward. [See the empty pockets and insert positions](renders/seats.png).

1. Run the [insert and crown trials](mechanical/FIT.md). With all electronics out, install six M1.6 heat-set inserts from the rear (+Y insertion direction). Support the wall and set each insert square, just below its boss face. Let the print cool and check for distortion.
2. Prepare the sensor leads. Slide each board into its seat and install the matching plate with two M1.6 × 4 mm slotted countersunk screws. The radar arch clears its rear components. Route the camera flex through the lower opening. Fit the depth plate along the lower and right edges, clear of the solder row.
3. Start both screws by hand and alternate sides until the plate rests on the bosses. The modeled capture clearance is about 0.2 mm front to back. Check for movement and board strain. Correct the fit if a board rattles or binds. Never tighten against a PCB to take up slack.

### Replace a module

Disconnect USB and the battery. Support the fascia as you lift it. Unplug J12 and J13 by their housings and release the camera flex latch. Free the other fascia leads as needed. Lift out the [audio cassette](audio/README.md) and move the light and vent boards and wiring clear. Keep the crown accessible from the hinge side.

With the detached fascia on the bench, undo only the chosen plate's two screws with a slim slotted bit. Pull the plate, then the board, straight toward the hinge (−Y) for 12 mm before lifting away. Guide any attached pigtail or flex by hand. Refit in reverse, replace the speaker gasket and verify pin 1. Check camera focus, overlay alignment and radar response after service.

The [Blender clearance test](mechanical/service.py) samples removal every 0.25 mm with both adjacent modules fastened. It checks a Ø3.3 × 18 mm bit, 6 mm screw withdrawal and 12 mm of plate and sensor travel. It also reimports the exported STLs and repeats the plate and dummy-board withdrawal checks against the crown coupon. It excludes the driver handle, flexible cables and cleared accessories. Try a short right-angle driver on the coupon. Verify real tool access, connector reach, radar response near the metal hardware and retention under vibration before relying on the assembly.

## Wiring

[![J12 radar and J13 ToF wire routes](renders/wiring-guide.png)](renders/harness.png)

Viewed from behind, the five J12 leads descend at the left edge of the carrier. The four J13 leads pass across the crown behind the camera, above the amplifier and below the vent board. Solder the leads at the module end and terminate each pigtail in a removable plug at the carrier. Use matching low-profile 2.54 mm sockets in the existing J12 and J13 through-holes. The model allows about 7.8 mm above the board for the mated pair. J12 exits toward −X and J13 toward +Y. Orange marks pin 1 (ground). Verify the selected connector stack and mark polarity on both halves. A prewired replacement can be swapped without soldering. Secure the insulated portions near the carrier with strain relief and provide service slack without crossing the flex or optical and antenna openings.

| Signal | Blender color | J12 route, mm | J13 route, mm |
|---|---|---:|---:|
| Ground | Black | 36.6 | 65.5 |
| Supply | Red | 39.7 | 65.1 |
| SDA | Mint | 42.9 | 64.9 |
| SCL | Amber | 46.2 | 65.0 |
| OUT | Ivory | 49.4 | — |

These are nominal centerlines for 0.54 mm OD leads, excluding stripping, strain relief and service loops. The carrier ends follow KiCad pad coordinates. Module-side pads indicate routing space only. Match by signal name on the real breakout, verify the lead ratings and trim after a trial assembly. The [radar datasheet, section 5](https://dl.espressif.com/AE/esp_iot_solution/MS58-3909S68U4-3V3-G-NLS-IIC%20Data%20Sheet%20V1.0.pdf) gives VCC, GND, OUT, SDA, SCL on pads 1–5. **J12 pins 1–5 correspond to radar pads 2, 1, 4, 5, 3.**

U1 uses the Sense camera socket directly. The carrier only exposes the XIAO headers. Camera SCCB uses I²C controller 1 on SDA40/SCL39. XCLK is GPIO10, PCLK 13, VSYNC 38, HREF 47 and D0 through D7 are 15, 17, 18, 16, 14, 12, 11, 48. **Leave microSD empty.** The firmware drives CS21 high and reuses shared pins for the display and amplifier.

J12 takes the five-way radar plug. Match signals to the radar markings before applying power. The numbering here belongs to the carrier.

| J12 | Signal | Destination |
|---|---|---|
| 1 | Ground | GND |
| 2 | V33 | 3.3 V supply with 100 nF at module |
| 3 | SDA | GPIO5, bus 0 |
| 4 | SCL | GPIO6, bus 0 |
| 5 | RAD_OUT | Active high via R18 (1 kΩ) to U6 P0 |

U6 is a PCF8574DW at 0x22. C8 and C9 are 100 nF bypass capacitors. [espp::At581x](https://github.com/esp-cpp/espp/tree/v1.6.0/components/at581x) configures the radar at 0x28. Confirm both addresses, OUT polarity and idle level. A broken OUT lead can look like continuous motion because P0 is weakly pulled high. Check detection with the scanner stationary, then move the scanner in an empty room to characterize false alarms. Motion alone cannot identify people or reliably detect a still occupant.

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

## Nine-axis IMU

The Rev M carrier uses a [JST SM04B-SRSS-TB](https://www.jst-mfg.com/product/pdf/eng/eSH.pdf) side-entry surface-mount connector at J4. The [Adafruit 4554 ICM-20948](https://www.adafruit.com/product/4554) already has matching QT sockets. The interface stays on I²C at 0x69. Leave AD0 at default. Use a four-wire QT-to-QT cable such as [Adafruit 4399](https://www.adafruit.com/product/4399). A Rev L board lacks both the footprint and the new mounting holes.

### Fit and service

1. Disconnect USB and the battery. Start with the carrier out of its housing. With USB at the top, check J4 opens to the right. Pin 1 is the lower contact near the dot. Check continuity from pins 1–4 to GND, 3.3 V, SDA and SCL on the breakout before applying power. The two large solder tabs are mechanical. J2 and J3 moved 2.54 mm toward USB to clear the screws.
2. Print the [bridge](mechanical/print/IMU%20bridge.stl) with the flat module seat down, feet up. Put its feet on the two Ø2.3 carrier holes at (13.97, 40.64) and (34.29, 40.64) mm from the upper left. Both arms extend toward the hinge. The bridge underside is 0.35 mm above the nominal SOIC tops. Check that it clears the leads and does not rock or load either chip.
3. Place the module component side up with its long edge parallel to the hinge. Use the two mounting holes nearest USB, 20.32 mm apart per [Adafruit's Eagle layout](https://github.com/adafruit/Adafruit-ICM20948-PCB). Verify the actual revision and six-face axis response. The modeled center is (−6.35, 16.51) mm in the shell. The seat is 4.4 mm above the main PCB. Check the edge under the TFT with the actual display and wires.
4. Pass two M2 × 10 nonmagnetic machine screws through the breakout, bridge and carrier. Fit M2 nuts beneath the carrier. Tighten evenly until seated. Verify the screw ends clear the gauge and its JST leads. Both fasteners are outside the battery footprint.
5. Insert both plugs from the right. Use the right-hand IMU socket. Let the loop lie inside the side wall between the J6 leads and the TFT. The four modeled wire paths measure 42–47 mm between plug exits. Measure the actual flexible length excluding housings, then check bend radius, slack and connector access with the fascia in place. If a nominal 50 mm assembly is too short, use a longer harness and verify its extra loop. The model shows a proposed wire path and plug envelopes. Avoid trapping the loop under a boss or loading either socket.
6. To replace the IMU, disconnect power, open the housing and lift the carrier enough to support the nuts. Pull on the plug bodies, release the two screws and lift off the module. Preserve the bridge and both nuts. No adhesive or desoldering is required.

![Bridge on the bare carrier](renders/detail-seat.png)
![IMU screws](renders/detail-bolted.png)
![QT harness](renders/detail-inertial.png)

Press MODE past overlay. [Motion](main/motion.hpp) uses ESPP to read XYZ acceleration (mg), angular rate (degrees/s) and magnetic field (µT) in sensor axes. Allow a refresh after startup. Streaming adds IMU rows with three space-separated triples. Stored survey records retain acceleration only. An older LIS3DH at 0x18 still provides acceleration only.

Check approximately 1000 mg total at rest, near-zero stationary rate and a response on each axis as you turn the unit. Compare the field outside the shell, installed with the lid open, and during speaker playback. The latch magnets, Hall magnet and speaker can bias or saturate the reading. These are uncalibrated field values. Do not use them for heading. Check sleep current after closing and fresh readings after reopening.

## 3D attitude and heading

Press MODE after numeric IMU for a [render3d view](main/depth.hpp) of the instrument. The white triangle marks its nose. The red index marks magnetic north. The top readout estimates clockwise magnetic heading in degrees. The bottom shows pitch (nose up positive) and roll (right side down positive). The cyan arrow shows specific force including gravity. The amber arrow shows the angular velocity vector using the right-hand rule. Their lengths saturate near 1.14 g and 70 degrees/s to stay on screen. Read the OLED for magnitudes or the numeric page for axis values.

[Attitude](main/attitude.hpp) projects the field onto the plane perpendicular to measured acceleration. This estimates tilt when steady. The gyro is visualized separately. No integration or true-north correction is applied. Expect errors during translation. With acceleration outside 0.8–1.2 g, the nose near vertical, field outside 20–75 µT or horizontal field at most 5 µT, heading is suppressed. Tilt then uses the instrument nose as its horizontal reference. Those heuristics cannot detect all magnetic distortion.

Use +X right, +Y toward the USB edge and +Z toward the viewer. Verify the mounted axes from the silk and a six-face test. The [ICM-20948 axis drawings, figures 12 and 13](https://www.ledsc.com/uploadfile/down/DS-000189-ICM-20948-v1.6.pdf#page=83) show the reversed magnetic Y and Z axes. Adjust the mount transform if the board is rotated. With the case fully assembled and open, capture raw IMU rows through slow rotations in all directions, away from metal. Set each raw bias to the midpoint of its extrema and each gain to the mean half-span divided by that axis's half-span. Reject saturated or incomplete sweeps. Rebuild and compare against a reference compass at multiple headings and tilts, with audio on and off. Keep this as an experimental readout until verified. If the bias changes with speaker drive or case position, move the sensor or increase separation before trusting it.
