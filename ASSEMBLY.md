# Revision E assembly

Use this guide together with the [folding panel BOM and wiring instructions](PANEL.md). Use the Rev E main board and fascia with the Rev D door board and housing. Follow the [audio assembly guide](audio/README.md) before closing the fascia. Thread the cable before securing either board.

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
| Pack | [Adafruit 2011](https://www.adafruit.com/product/2011), protected 1S 3.7 V 2000 mAh | 60 × 36 × 7 nominal, 4.2 V full, JST PH |
| J6, J7 | [Adafruit 5580 MAX17048](https://www.adafruit.com/product/5580) and mating JST PH pigtail | Gauge address 0x36, both JST sockets in parallel |
| J8 | Maintained SPST slide switch rated ≥2 A DC at 5 V | Body envelope 14 × 6 × 6, actuator 4 × 3.8 projecting 5, check travel in 11 × 4.6 slot |
| J9 | Two insulated flexible leads | Solder to XIAO underside battery pads before fitting U1 |
| SW1–3 | Three [Omron B3F-1000](https://omronfs.omron.com/en_US/ecb/products/pdf/en-b3f.pdf) | 6 × 6 body, 4.3 high, 6.5 × 4.5 lead pattern |
| R3, R16 | 100 kΩ, 10 kΩ axial respectively, 7.62 pitch | GAIN and SD pull-ups |
| C5, C6 | 47 µF and 100 nF respectively, 2.54 pitch, ≥6.3 V | U4 supply bypass, observe polarity if polarized |
| U4, LS1 | Adafruit 3006 MAX98357A and CDS-15118B-L100 | [Wire and mount in the audio cradle](audio/README.md) |
| R1, R2 | Two optional axial 4.7 kΩ, 7.62 pitch | Leave empty if module pull-ups suffice |
| C1, C2 | 100 nF and 10 µF ceramic, ≥6.3 V | Radial, 2.54 pitch, nonpolar |
| Carrier | 60.96 × 114.30 × 1.6 FR4, two layers | 2.54 pitch solder tails, stranded wire and insulating mounting pads |
| Case | PETG, four M2.5 × 8 and six M2.5 × 6 plastic tapping screws, two smooth 2 × 26 hinge pins | Low heads ≤5 diameter, ≤1.25 high. Thin adhesive vinyl for markings |

Use 3.3 V logic and peripheral supply. J7–9 carry raw pack voltage. Pin 1 is the rounded square at the left end of each harness viewed from above with USB at the top. Solder flexible leads directly and follow signal names at the breakout end. Module connector orders vary.

| Connector | From pad 1 to the right |
|---|---|
| J1 through J4 and J6 | GND, 3V3, SDA (GPIO5), SCL (GPIO6) |
| J5 | DC (GPIO1), RESET (GPIO2), CS (GPIO4), GND, 3V3, CLK (GPIO7), MOSI (GPIO9) |
| J7 | Gauge second JST positive, negative |
| J8 | CELL to switch, switched return to BAT |
| J9 | XIAO BAT+, BAT− |
| J10 | GND, SDA, SCL, 3V3 to door J1 |

## Battery and controls

~~~text
Protected pack ── MAX17048 JST pair ── J7+ ── J8 switch ── J9+ ── XIAO BAT+
                      │                J7− ── ground ───── J9− ── XIAO BAT−
                      └── J6 I²C + 3V3 logic                       │
                                                        onboard charger ↔ USB-C
~~~

The [gauge sockets share the same battery rail](https://learn.adafruit.com/adafruit-max17048-lipoly-liion-fuel-gauge-and-battery-monitor/pinouts). Wire J6 to GND, VIN, SDA and SCL. Leave the gauge BAT breakout pin unused. Verify polarity at both ends of every cable with a meter before connecting the pack. Follow [Seeed’s battery pad diagram](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/#battery-usage). Use only a protected single-cell lithium pack compatible with the fitted XIAO charger. Check the pack's allowed current and temperature limits before charging.

**Slide ON to run or charge the pack.** OFF isolates the pack positive from the XIAO while the gauge remains connected to the cell. USB can still power the scanner and the gauge can still report charge. The OLED indicates estimated state of charge, not charging current. Disconnect the pack for storage. Neither USB VBUS nor 3V3 goes to the battery pads.

Each normally open key grounds a pulled-up input. SW1 is MODE on U3 P4, SW2 is HOLD on P5 and SW3 is RF on P6. GPIO43, GPIO44 and GPIO8 now drive U4. Never flash Rev E firmware on the Rev D carrier. Use USB Serial/JTAG for logs. Check the two terminals in each horizontal row are common and opposite rows connect only on press. The three-sample filter polls every 10 ms. Display changes follow the next survey refresh. RF shutdown waits for any active scan to finish.

If the TFT needs a backlight connection, use its documented 3.3 V input only on a breakout with current limiting. Verify the combined radio, amplifier, backlight and module load against the actual regulator and USB source. Leave U1's 5 V pin unconnected. Check parallel I²C pull-ups and 100 kHz rise times before populating R1/R2. Keep SPI leads short. Review the [XIAO pinout](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/) against U1 on a 1:1 print.

## Fit and finish

Use the board and print combination above. The three original main keycaps carry over. The shell is 88 wide. The closed body is about 49 deep and the open assembly is about 220 long. See the [side elevation](renders/side.png). All coordinates below use the **PCB** as the datum. Its USB edge is at Y = +63.5, the centerline at X = 0 and the PCB underside at Z = 0. The case is asymmetric about this origin.


<img src="renders/power.png" width="260" alt="Battery bay and gauge"><img src="renders/inside.png" width="260" alt="Carrier and switch locations">

1. Slice in mm at 100%. Print one housing, one fascia, one Audio cradle, one shield, one Door back, eleven Door keys and **three copies of Key 1**. Try PETG with 0.2 layers and four walls. Print the housing floor down, fascia with the sensor head up, and door outer face down. Use supports for knuckles, overhangs and the hollow sensor head. Start with light infill in the door and check hinge loading before fitting electronics. Print the keys face down. Clear the hinge bores to 2.5. Dry-fit with a dummy pack first.
2. Fit the insulated pack in the rounded lower bay with the lead toward the gauge. Use thin removable battery mounting strips, protect against abrasion and leave room for expansion. Secure the gauge on insulating tape near (0, 36) under the PCB and the switch at the right-side slot centered on Y = 22. Check plug access and wire bends before bonding. Route along the side channels, clear of screws. Disconnect power during assembly.
3. Trim and insulate all underside leads. Check no metal can touch the pack or gauge. Seat the board on six posts with M2.5 × 6 screws. The component surface sits 1.6 above the post tops. Leave 1.5 between U1 and the carrier for the battery wires and align USB to the north opening. Fit the antenna along the upper left wall centered on Y = 34 above the relocated screw boss.
4. With the hinge south and +Y north, center the TFT active area at (9, −9) behind the flat 30 × 30 opening. Mount the OLED under the 45° face with its top toward the sensor head. The outer window center is (0, 21.5, 24.5). Position the module behind the window along its normal. Use insulating perimeter tape and shims. Place the BH1750 under (−23, 56) and the SHT31 under (19, 51) inside the crown. The LIS3DH sits under the left indicator strip at (−20, −10). Keep ventilation slots clear. Route the TFT cable north along the PCB and leave service loops for the upper sensors. Check the display boards, solder joints and cables against the available space before bonding.
5. Mount the [speaker and amplifier](audio/README.md) and check wire clearance. Insert each retained plunger from underneath the fascia. Centers are X = −20.32, 0, +20.32 at Y = −35.56. The nominal stem gap is 0.1. Test each switch for free return and adjust stem length for printer and switch tolerances. Fit the four M2.5 × 8 screws. Align the two knuckle sets at X = ±25, Y = −62.5, Z = 17.5. Slide a 2 × 26 pin into each set from its outer side. Retain one end of each pin only. Check friction and support the door during use. The design has no latch or positive stop. Check that closing the cover does not actuate a key.
6. Use satin gray for the case and door, cream for the three keys and dark gray for the panel backgrounds. Print the [markings](mechanical/decals.svg) at actual size on white adhesive stock, check the 50 mm line and trim each island. The crown, tilted OLED surround, instrument bay, inner door and beveled ID strip are separate groups on the sheet. Separate every movable key label and punch through each LED window. Mount the prewired lamps behind the cutouts before assembly. Keep the moving parts clear. See [open](renders/survey.png) and [closed](renders/closed.png) views.

## Bring-up

Check for shorts with power off. First flash U1, then add the modules one at a time with power disconnected between changes. Monitor the 3.3 V rail during Wi-Fi scans and check USB enumeration and repeated resets. Verify display orientation and row offsets with your chosen panels.

Cover the light port, tip the enclosure through each axis and compare temperature and humidity with a reference after warm-up. A stationary horizontal unit should show about ±1000 mg on Z. Check the strongest Wi-Fi reading changes as you move. Record self-heating and optical shading before treating these as calibrated measurements.


Test the switch and continuity without a cell, then verify the three main keys and eleven door keys over USB. Check the gauge against a meter on battery power. Verify charge current, termination, temperature and USB insertion/removal under actual load on the open bench before closing the enclosure. Do not leave charging unattended. Measure runtime in both RF states before quoting endurance.
