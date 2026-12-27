# Forward camera and presence radar study

[Blender study](mechanical/Sensor%20head%20study.blend) · [Fit shell](mechanical/Sensor%20head%20trial.stl) · [Generator](mechanical/head.py)

![Top edge with an optical aperture above USB-C and a nonmetallic radar window](renders/head.png)

The existing Rev F carrier uses a base XIAO ESP32-S3. There is currently no camera or radar on the production BOM. This separate model tests placement and aiming without cutting the Rev G crown. No changes to the production board or firmware are implied.

## Camera

Use a [XIAO ESP32-S3 Sense](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/) as the first bench prototype. Its expansion connector exposes the camera signals separately from D0–D10, which are already occupied. Confirm the supplied camera before sizing the mount. Seeed lists OV5640 and OV3660 variants. The [ESPP Sense BSP](https://github.com/esp-cpp/espp/tree/v1.6.0/components/xiao-esp32s3-sense) provides camera pin helpers. Verify their mapping against the actual board before using [esp32-camera](https://github.com/espressif/esp32-camera).

| Function | ESP32-S3 GPIO |
|---|---|
| Camera XCLK, PCLK, VSYNC, HREF | 10, 13, 38, 47 |
| Camera data from Y2 to Y9 | 15, 17, 18, 16, 14, 12, 11, 48 |
| Camera SCCB data, clock | 40, 39 |
| Existing sensor I²C data, clock | 5, 6 |
| Keep Sense microSD unused | Its CLK, MISO and MOSI overlap GPIO7, 8 and 9 on the TFT and amplifier |

Leave the card slot empty. Verify SD chip select, pull-ups and signal loading. Check expansion board clearance over the carrier, USB plug, crown and audio cradle. Start with one JPEG buffer in PSRAM, decode and crop to the 240-square TFT. Keep camera preview opt-in, release capture when the lid closes and avoid storing images by default.

The lens axis is **+Y**, straight out of the USB end while both screens face the operator. The assumed 14 × 14 mm camera envelope is centered at X −22, Y 71.6, Z 22.8 mm. The aperture is Ø12.7 mm. The center is roughly 34 mm from the modeled XIAO center in a straight line. The real flex path needs additional length for connectors and bends. Measure lens protrusion, focus, orientation, ribbon reach, pitch and contact side before selecting a flex. Avoid sharp creases. Test with an asymmetric chart to catch rotation or mirroring.

## BOX-3 style sensing

The [ESPP AT581X driver](https://github.com/esp-cpp/espp/tree/v1.6.0/components/at581x) specifically covers the MoreSense MS58-3909S68U4 in the BOX-3 sensor dock. Select the 3.3 V I²C variant. The [module datasheet](https://dl.espressif.com/AE/esp_iot_solution/MS58-3909S68U4-3V3-G-NLS-IIC%20Data%20Sheet%20V1.0.pdf) specifies 39 × 9 mm and recommends at least 5 mm clear space in front of the antenna.

* Configure espp::At581x on the main bus at its [default 0x28 address](https://github.com/esp-cpp/espp/blob/v1.6.0/components/at581x/include/at581x.hpp). Detection comes out on a separate active-high pin. The dock GPIO numbers are inappropriate for this layout.
* Add a main-side PCF8574 at unused 0x22 with P0 released high as an input, subject to checking the output levels and sink current. Poll P0 faster than the configured radar hold time. No extra hinge conductors are needed. Confirm the hold time and startup behavior before presenting a reading. The base board has no free header GPIO.
* Treat detections as nearby motion. Moving the scanner itself can trigger the radar. Compare with the LIS3DH and flag readings while moving. Test stationary people, empty rooms, moving doors and a moving operator. Preserve Hall-only wake and switch off the radar transmitter when folded.
* Verify 3.3 V headroom under camera, Wi-Fi, loudspeaker and backlight load. Test antenna behavior with the speaker, wiring and final plastic fitted. Do not put metallic paint, foil, a metal grille or a PCB ground plane in front of the radar.

## Fit trial

Print the single 72 × 14 × 19 mm shell with its flat front toward the bed and rear cavities up. Temporarily tape it to the crown above USB with approximately 0.3 mm mounting film. Fit dummy parts first. The camera is at negative X and the radar center is X +12, Y 72.9, Z 22.8 mm. Face the antenna toward +Y. The model reserves 5.7 mm from its assumed front plane to the inside of the window. The window graphics are nonmetallic surface artwork. Use temporary insulating shims to locate both boards. The underside openings allow external test leads. Check cable clearance with an actual USB plug.

Blender checks shell intersections against the modeled boards, lens, USB socket, housing, fascia and open door. The rear is open for fitting. Final retainers, the internal flex route, a crown feedthrough and PCB changes depend on the actual camera assembly and radar samples.
