# Rev A build guide

All dimensions are millimetres. Verify actual breakout boards on paper templates before ordering a PCB or printing a full enclosure. The Blender electronics are placement envelopes. Headers, wiring, adhesive and fasteners need individual fit checks.

## Shopping list and carrier

| Ref | Part | Configuration |
|---|---|---|
| U1 | [Seeed XIAO ESP32-S3](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/) with supplied 2.4 GHz flex antenna | Base module, USB north, 2 × 7 pins on 15.24 row spacing |
| J1 | SSD1306 0.96 inch OLED, 128 × 64 | I²C 0x3C, four wires |
| J2 | [SHT31](https://learn.adafruit.com/adafruit-sht31-d-temperature-and-humidity-sensor-breakout) | 0x44, ADDR low |
| J3 | BH1750 light module | 0x23, ADDR low, continuous high resolution |
| J4 | [LIS3DH](https://learn.adafruit.com/adafruit-lis3dh-triple-axis-accelerometer-breakout) | 0x18, CS high and SDO low, ±2 g |
| J5 | ST7789 1.54 inch 240 × 240 SPI TFT | Exposed CS, zero row offset, 3.3 V compatible with onboard backlight limiting |
| R1, R2 | Two optional axial 4.7 kΩ, 7.62 pitch | Leave empty if module pull-ups suffice |
| C1, C2 | 100 nF and 10 µF ceramic, ≥6.3 V | Radial, 2.54 pitch, nonpolar |
| Carrier | 50.8 × 43.18 × 1.6 FR4, two layers | 2.54 pitch solder tails, stranded wire and insulating mounting pads |
| Case | PETG, four M2.5 × 8 plastic tapping screws, smooth 2 × 74 hinge pin | Low heads ≤5 diameter, ≤1.25 high. Thin adhesive vinyl for markings |

Use 3.3 V power and logic throughout the carrier. Pin 1 is the rounded square at the left end of each harness viewed from above with USB at the top. Solder flexible leads directly and follow signal names at the breakout end. Module connector orders vary.

| Connector | From pad 1 to the right |
|---|---|
| J1 through J4 | GND, 3V3, SDA (GPIO5), SCL (GPIO6) |
| J5 | DC (GPIO1), RESET (GPIO2), CS (GPIO4), GND, 3V3, CLK (GPIO7), MOSI (GPIO9) |

If the TFT needs a backlight connection, use its documented 3.3 V input only on a breakout with current limiting. Verify the combined radio, backlight and module load against the actual regulator and USB source. The carrier leaves the XIAO 5 V and battery connections unused. Check parallel I²C pull-ups and 100 kHz rise times before populating R1/R2. Keep SPI leads short. Review the [XIAO pinout](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/) against U1 on a 1:1 print.

## Fit and finish

<img src="renders/inside.png" width="300" align="right" alt="Top-down internal placement study with the fascia hidden">

1. Slice at 100% in mm. Start with 0.2 layers, four perimeters and a 0.4 nozzle. Put the housing floor down and print both flat panels with support under raised knuckles. Check a hinge coupon first. Clear bores to 2.5 and deburr the pin.
2. Seat the carrier component-side up on insulating spacers. Target 3 between the inner floor and PCB underside, and about 1 between PCB and XIAO. Trim leads. Align USB with the 18 × 11 north cutout before bonding. Shim to suit the actual connector. Attach the antenna before powering on and adhere it to the left inner wall above the vents, away from copper, screws and cables.
3. Looking down on the face with the hinge south, measure from the deck center with +Y north. Center the TFT active area at (−10, 32) behind the 30 square opening and the OLED at (−15, −12) behind the 24 × 14 opening. Use thin insulating adhesive around the perimeter or add shims to the PCB edges. Avoid pressure on the display glass.
4. Align the light sensor at (28, 44) and SHT31 at (27, 28) behind the slots. Keep glue clear of the sensor openings. Fix the accelerometer rigidly near (0, −36), X right and Y north. Check for interference with display boards and the harness. Leave service slack to lift the fascia.
5. Dry-fit the four screws in the 2 mm pilots. Slide the center knuckle between the outer pair and insert the pin. Retain at one outer end only. Check the cover clears the graphics and fasteners. There is no latch. Print [the SVG](mechanical/decals.svg) on white adhesive stock at actual size, verify the 50 mm line, trim the islands and align them to the [front render](renders/survey.png).

<br clear="right">

## Bring-up

Check for shorts with power off. First flash U1, then add the modules one at a time with power disconnected between changes. Monitor the 3.3 V rail during Wi-Fi scans and check USB enumeration and repeated resets. Verify display orientation and row offsets with your chosen panels.

Cover the light port, tip the enclosure through each axis and compare temperature and humidity with a reference after warm-up. A stationary horizontal unit should show about ±1000 mg on Z. Check the strongest Wi-Fi reading changes as you move. Record self-heating and optical shading before treating these as calibrated measurements.
