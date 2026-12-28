# Revision M assembly

[Power and wiring diagrams](POWER.md) cover the current XIAO and a separate P4 bench option. Use sheets 1 and 2 for Rev M. Never fit both hosts to one carrier.

Print one of each [Rev K keeper](SENSORS.md#sensor-retention) for the camera, radar and ToF module. Use this guide together with the [folding panel BOM and wiring instructions](PANEL.md). Use the Rev M main board and Rev L door board, Rev I audio cradle, Rev K fascia and plates and Rev L housing and flip shield. Start with the [hinge and catch fit tests](mechanical/FIT.md). Follow the [audio assembly guide](audio/README.md) before closing the fascia. Thread the cable before securing either board.

All dimensions are millimetres. Verify actual breakout boards on paper templates before ordering a PCB or printing a full enclosure. The Blender electronics are placement envelopes. Headers, wiring, adhesive and fasteners need individual fit checks.

## Shopping list and carrier

| Ref | Part | Configuration |
|---|---|---|
| U1 | [Seeed XIAO ESP32-S3 Sense](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/) with supplied 2.4 GHz flex antenna | With camera daughterboard, empty SD slot, USB north, 2 × 7 pins on 15.24 row spacing |
| J1 | SSD1306 0.96 inch OLED, 128 × 64 | I²C 0x3C, four wires |
| J2 | [SHT31](https://learn.adafruit.com/adafruit-sht31-d-temperature-and-humidity-sensor-breakout) | 0x44, ADDR low |
| J3 | BH1750 light module | 0x23, ADDR low, continuous high resolution |
| J4 | [Adafruit 4554 ICM-20948](https://www.adafruit.com/product/4554) | 0x69, GND / VIN (3V3) / SDA / SCL in J4 order. [Mounting and checks](SENSORS.md#nine-axis-imu) |
| J5 | ST7789 1.54 inch 240 × 240 SPI TFT | Exposed CS, zero row offset, 3.3 V compatible with onboard backlight limiting and separate active-high logic enable |
| U5 | [TI DRV5032FALPG](https://www.ti.com/lit/ds/symlink/drv5032.pdf) omnipolar Hall switch, TO-92 | Remote on three insulated wires, always on 3.3 V |
| J4 hardware | One JST SM04B-SRSS-TB side-entry SMD socket and one [50 mm QT-to-QT lead](https://www.adafruit.com/product/4399) | Both sockets face the right side with USB up |
| IMU mount | One [bridge](mechanical/print/IMU%20bridge.stl), two nonmagnetic M2 × 10 screws and two matching nuts | Head Ø3.8 × 1.6 max, nut 4 mm across flats, 1.6 thick. Install before seating the PCB |
| Catches | Axial N42 neodymium discs, two Ø6 × 2, two Ø6 × 1.5, four Ø8 × 1.5 | Follow [the polarity diagram and stop dimensions](mechanical/FIT.md) before bonding |
| M1 | Axially magnetized N42 neodymium disc, Ø4 × 1 | Mechanical part inside the flip shield |
| R17, C7 | 100 kΩ and 100 nF ceramic, both 0805 | Pull-up and bypass on carrier. Add 100 nF directly across the remote sensor supply leads |
| J11 | Two backlight control pads | Logic only, see below |
| Pack | [Adafruit 2011](https://www.adafruit.com/product/2011), protected 1S 3.7 V 2000 mAh | 60 × 36 × 7 nominal, 4.2 V full, JST PH |
| J6, J7 | [Adafruit 5580 MAX17048](https://www.adafruit.com/product/5580) and mating JST PH pigtail | Gauge address 0x36, both JST sockets in parallel |
| J8 | Maintained SPST slide switch rated ≥2 A DC at 5 V | Body envelope 14 × 6 × 6, actuator 4 × 3.8 projecting 5, check travel in 11 × 4.6 slot |
| J9 | Two insulated flexible leads | Solder to XIAO underside battery pads before fitting U1 |
| SW1–3 | Three [Omron B3FS-1000P](https://components.omron.com/system/files/2024-11/datasheet_pdf/A113-E1.pdf) | 6 × 6 body, 4.3 high, 8 × 4.5 pad centers |
| R3, R16 | 100 kΩ, 10 kΩ respectively, both 0805 | GAIN and SD pull-ups |
| C5, C6 | 47 µF 1210 and 100 nF 0805 ceramic, ≥6.3 V | U4 supply bypass, verify effective capacitance at 3.3 V |
| J13 | Pololu 3417 VL53L5CX, 4 leads and removable 1×4 plug | [Depth mounting and optical check](SENSORS.md) |
| J12 | MoreSense MS58-3909S68U4-3V3-G-NLS-IIC, five flexible leads and removable 1×5 plug, 100 nF local bypass | [Sensor mounting guide](SENSORS.md) |
| R18 | 1 kΩ 0805 series resistor | U6, C8 and C9 included in panel BOM |
| U4, LS1 | Adafruit 3006 MAX98357A and CDS-15118B-L100 | [Wire and mount in the audio cradle](audio/README.md) |
| R1, R2 | Two optional 4.7 kΩ 0805 | Leave empty if module pull-ups suffice |
| C1, C2 | 100 nF and 10 µF ceramic, ≥6.3 V | 0805 and 1206 respectively |
| Carrier | 60.96 × 114.30 × 1.6 FR4, two layers | 2.54 pitch solder tails, stranded wire and insulating mounting pads |
| Sensor plates | Six M1.6 × 4 slotted countersunk screws (90°), six M1.6 × 3 brass heat-set inserts, one spare insert for testing | [Check the pilot and head diameters](mechanical/FIT.md) before ordering |
| Carrier sockets | One 1×4 and one 1×5 low-profile 2.54 mm socket to match the plugs | Check pin fit, height and side exits on [J12 and J13](SENSORS.md#wiring) |
| Case | PETG, four M2.5 × 8 and six M2.5 × 6 plastic tapping screws, two smooth 2 × 26 hinge pins | Low heads ≤5 diameter, ≤1.25 high. Thin adhesive vinyl for markings |

Use 3.3 V logic and peripheral supply. J7–9 carry raw pack voltage. Identify pin 1 by its rounded square pad. J12 runs vertically with pin 1 toward USB. Solder flexible leads directly and follow signal names at the breakout end. Module connector orders vary.

| Connector | In increasing pad number order |
|---|---|
| J1 through J4 and J6 | GND, 3V3, SDA (GPIO5), SCL (GPIO6) |
| J5 | DC (GPIO1), RESET (GPIO2), CS (GPIO4), GND, 3V3, CLK (GPIO7), MOSI (GPIO9) |
| J7 | Gauge second JST positive, negative |
| J8 | CELL to switch, switched return to BAT |
| J9 | XIAO BAT+, BAT− |
| J13 | 1 GND, 2 VIN (V33), 3 SDA, 4 SCL |
| J12 | 1 GND, 2 V33, 3 SDA, 4 SCL, 5 RAD_OUT to R18 and U6 P0 |
| J10 | GND, SDA, SCL, 3V3 to door J1 |
| U5 | 1 VCC (3V3), 2 GND, 3 OUT (LID_OPEN to XIAO D2/GPIO3) |
| J11 | 1 LID_OPEN to active-high backlight enable, 2 GND |

## Magnetic wake

<img src="renders/hall.png" width="400" alt="Closed alignment with the magnet above the flat face of the Hall sensor, shells hidden">

The [DRV5032FA](https://www.ti.com/lit/ds/symlink/drv5032.pdf) samples at 20 Hz. Either pole can pull its push-pull output low. R17 normally holds the input high if the sensor is disconnected. The stock [XIAO ESP32-S3](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/) exposes GPIO3 as D2. Leave the [JTAG strap eFuse](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-guides/jtag-debugging/configure-other-jtag.html) at its factory setting. Boards with STRAP_JTAG_SEL programmed can change debug interface with lid position.

1. Disconnect USB and battery. Fit U5 inside the fascia, centered at (33, −14, 13) with its flat face toward the door and leads toward +Y. Follow TI figure 5-5 for LPG pin numbering. The three pads on the carrier terminate wires. Insulate leads individually and keep the sensor bypass close to pins 1 and 2.
2. Seat M1 in the Ø4.4 blind pocket from the PCB side of the open shield, centered at (33, −111, 16.15). Place its south face against the pocket floor and north toward the door PCB. Temporarily secure it for testing. After confirming operation, bond it with epoxy and let it cure before installing the door PCB. Keep the small magnet secured and away from children.
3. Wire J11 to a buffered active-high BL input. [This display pin guide](https://learn.adafruit.com/adafruit-1-3-and-1-54-240-x-240-wide-angle-tft-lcd-displays/pinouts) illustrates the control type. Check the actual module outline against the 34 × 34 model and verify the enable pin voltage and pull-up before connection. A bare LED anode or a permanently lit backlight needs a separate driver or compatible module.
4. Test on USB with the door open for flashing. Confirm U5 OUT is near 3.3 V open and near ground closed with J11 connected. Blender predicts 5.85 mm center separation closed and 22.61 mm at 20° open. These are mechanical distances. Check actual switching with the speaker installed, at different hinge angles and across print tolerances. Check for false triggers during playback.
5. Power on closed and confirm silence. Open for one chirp. Save a reading, change volume, close during a scan or playback, then reopen. Check both displays, all lamps, audio, saved readings and RF recovery. Repeat with mute and with RF disabled. Verify brief field changes do not retrigger the chirp. Measure closed and open current on battery with USB removed.

The [field model](mechanical/hall.py) integrates the two faces of M1 and approximates the eight more distant catch magnets as dipoles in the specified orientations. At 1.30 T remanence it predicts 10.81 mT closed and 0.03 mT at 20° open. With 1 mm extra separation, 1 mm lateral offset of M1 and 1.25 T for M1 against 1.35 T catches it predicts 6.25 mT closed. The sampled open cases from 20° to 164° stay below 0.20 mT. Compare with the [FA limits in section 6.6](https://www.ti.com/lit/ds/symlink/drv5032.pdf) of 4.8 mT maximum operate and 0.5 mT minimum release. The model omits the speaker, ferromagnetic hardware and actual die offset. Verify with the speaker and all nine magnets fitted.

The [lid filter](main/lid.hpp) requires twelve closed samples and six open samples at nominal 10 ms intervals. The backlight follows the Hall output directly. Firmware stops Wi-Fi, mutes U4, blanks the lamps, sleeps both display controllers and powers down the BH1750 and IMU. The SHT31 uses single-shot measurements. [GPIO high-level wake from light sleep](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/system/sleep_modes.html) preserves RAM. Keep the battery switch on. The regulator, Hall sensor, expanders and gauge remain supplied. USB charging is independent of the lid.

## Battery and controls

~~~text
Protected pack ── MAX17048 JST pair ── J7+ ── J8 switch ── J9+ ── XIAO BAT+
                      │                J7− ── ground ───── J9− ── XIAO BAT−
                      └── J6 I²C + 3V3 logic                       │
                                                        onboard charger ↔ USB-C
~~~

The [gauge sockets share the same battery rail](https://learn.adafruit.com/adafruit-max17048-lipoly-liion-fuel-gauge-and-battery-monitor/pinouts). Wire J6 to GND, VIN, SDA and SCL. Leave the gauge BAT breakout pin unused. Verify polarity at both ends of every cable with a meter before connecting the pack. Follow [Seeed’s battery pad diagram](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/#battery-usage). Use only a protected single-cell lithium pack compatible with the fitted XIAO charger. Check the pack's allowed current and temperature limits before charging.

**Slide ON to run or charge the pack.** OFF isolates the pack positive from the XIAO while the gauge remains connected to the cell. USB can still power the scanner and the gauge can still report charge. The OLED indicates estimated state of charge, not charging current. Disconnect the pack for storage. Neither USB VBUS nor 3V3 goes to the battery pads.

Each normally open key grounds a pulled-up input. SW1 is MODE on U3 P4, SW2 is HOLD on P5 and SW3 is RF on P6. GPIO43, GPIO44 and GPIO8 now drive U4. Never flash Rev F firmware on the Rev D carrier. Use USB Serial/JTAG for logs. Check the two terminals in each horizontal row are common and opposite rows connect only on press. The three-sample filter polls every 10 ms. Display changes follow the next survey refresh. RF shutdown waits for any active scan to finish.

Use a high-impedance 3.3 V logic input for backlight enable. Never put LED current through J11. Verify the combined radio, amplifier, backlight and module load against the actual regulator and USB source. Leave U1's 5 V pin unconnected. Check parallel I²C pull-ups and 100 kHz rise times before populating R1/R2. Keep SPI leads short. Review the [XIAO pinout](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/) against U1 on a 1:1 print.

## Fit and finish

Use the board and print combination above. The three original main keycaps carry over. The shell is 88 wide. The closed body is about 49 deep and the open assembly is about 220 long. See the [side elevation](renders/side.png). All coordinates below use the **PCB** as the datum. Its USB edge is at Y = +63.5, the centerline at X = 0 and the PCB underside at Z = 0. The case is asymmetric about this origin.


<img src="renders/power.png" width="260" alt="Battery bay and gauge"><img src="renders/inside.png" width="260" alt="Carrier and switch locations">

1. Slice in mm at 100%. Print one housing, one fascia, one Audio cradle, one each of Camera keeper, ToF keeper and Radar keeper, one shield, one Door back, eleven Door keys and **three copies of Key 1**. Try PETG with 0.2 layers and four walls. Print the housing floor down, fascia with the sensor head up, and door outer face down. Use supports for knuckles, overhangs and the hollow sensor head. Start with light infill in the door and check hinge loading before fitting electronics. Print the keys face down. Clear the hinge bores to 2.5. Dry-fit with a dummy pack first.
2. Fit the insulated pack in the rounded lower bay with the lead toward the gauge. Use thin removable battery mounting strips, protect against abrasion and leave room for expansion. Secure the gauge on insulating tape near (0, 36) under the PCB and the switch at the right-side slot centered on Y = 22. Check plug access and wire bends before bonding. Route along the side channels, clear of screws. Disconnect power during assembly.
3. Trim and insulate all underside leads. Check no metal can touch the pack or gauge. Seat the board on six posts with M2.5 × 6 screws. The component surface sits 1.6 above the post tops. Leave 1.5 between U1 and the carrier for the battery wires and align USB to the north opening. Fit the antenna along the upper left wall centered on Y = 34 above the relocated screw boss.
4. With the hinge south and +Y north, center the TFT active area at (9, −9) behind the flat 30 × 30 opening. Mount the OLED under the 45° face with its top toward the sensor head. The outer window center is (0, 21.5, 24.5). Position the module behind the window along its normal. Use insulating perimeter tape and shims. Place the BH1750 under (−23, 56) and the SHT31 under (19, 48) inside the crown. Check the [IMU assembly](SENSORS.md#nine-axis-imu) installed on the loose carrier before fitting the displays. Keep ventilation slots clear. Route the TFT cable north along the PCB and leave service loops for the upper sensors. Check the display boards, solder joints and cables against the available space before bonding.
5. Dry-fit [all three forward sensors](SENSORS.md), fit the six inserts with the electronics removed, then install the three modules with their plates and removable leads before seating the audio cradle. Mount the [speaker and amplifier](audio/README.md) and check wire clearance. Insert each retained plunger from underneath the fascia. Centers are X = −20.32, 0, +20.32 at Y = −35.56. The nominal stem gap is 0.1. Test each switch for free return and adjust stem length for printer and switch tolerances. Fit the four M2.5 × 8 screws. Align the two knuckle sets at X = ±25, Y = −62.5, Z = 17.5. Slide a 2 × 26 pin into each set from its outer side. Retain one end of each pin only. Fit the open stop pads and closure bumpers per the [fit guide](mechanical/FIT.md). Check retention and support the door until the stops have passed the load test. Check that closing the cover does not actuate a key.
6. Use satin gray for the case and door, cream for the three keys and dark gray for the panel backgrounds. Print the [markings](mechanical/decals.svg) at actual size on white adhesive stock, check the 50 mm line and trim each island. The crown, tilted OLED surround, instrument bay, inner door and beveled ID strip are separate groups on the sheet. Separate every movable key label and punch through each LED window. Mount the prewired lamps behind the cutouts before assembly. Keep the moving parts clear. See [open](renders/survey.png) and [closed](renders/closed.png) views.

## Bring-up

Check for shorts with power off. First flash U1, then add the modules one at a time with power disconnected between changes. Monitor the 3.3 V rail during Wi-Fi scans and check USB enumeration and repeated resets. Verify display orientation and row offsets with your chosen panels.

Cover the light port, tip the enclosure through each axis and compare temperature and humidity with a reference after warm-up. A stationary horizontal unit should show about ±1000 mg on Z. Check the strongest Wi-Fi reading changes as you move. Record self-heating and optical shading before treating these as calibrated measurements.


Test the switch and continuity without a cell, then verify the three main keys and eleven door keys over USB. Check the gauge against a meter on battery power. Verify charge current, termination, temperature and USB insertion/removal under actual load on the open bench before closing the enclosure. Do not leave charging unattended. Measure runtime in both RF states before quoting endurance.
