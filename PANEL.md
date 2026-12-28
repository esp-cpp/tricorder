# Rev L folding control panel

The [main board](electrical/Tricorder.kicad_pro) and [door board](electrical/Door/Tricorder.kicad_pro) are separate KiCad projects. Keep both local library tables with their respective projects. They share one 100 kHz I²C bus. Device U references start over on each board.

![Open boards and flat flex routing between hinge knuckles](renders/link.png)

## Controls

Each label below has its own normally open B3FS-1000P and retained plunger. The paired controls are independent. The OLED shows bank, record number, bank size and last action. Record 0 means the current sample. Display feedback arrives on the next survey refresh.

| Door switch | Expander bit | Legend | Action |
|---|---|---|---|
| SW1 | 24 P0 | ACPT | Exit recall and acknowledge the local alert |
| SW2 | 24 P1 | POOL | Recall latest saved reading |
| SW3 | 24 P2 | INTRSHP | Toggle USB console between human-readable logs and CSV survey rows |
| SW4 | 24 P3 | TRICRDR | Cycle field, spectrum, presence, camera, depth and overlay |
| SW5 | 24 P4 | EMRG | Toggle the local flashing alert. A short warning sounds on activation unless muted. No distress transmission |
| SW6 | 24 P5 | FWD | Next record, wrapping to first |
| SW7 | 24 P6 | INPUT | Store the latest sampled values, including any held sensor values |
| SW8 | 24 P7 | RVS | Previous record, wrapping to last |
| SW9 | 25 P0 | ERASE | Delete the displayed record only in recall mode |
| SW10 | 25 P1 | I | Select library I and exit recall |
| SW11 | 25 P2 | E | Select library E and exit recall |

With Rev L, hold ACPT first and tap FWD or RVS for volume, POOL for scan sounds or TRICRDR for [WAV playback](audio/README.md). ACPT also exits recall and acknowledges any alert when pressed.

Each bank holds eight readings in RAM. Saving a ninth replaces the oldest. Reset or removal of power clears both banks. Stored fields are temperature, relative humidity, light, acceleration and strongest Wi-Fi signal. Battery data stays live. HOLD only freezes environment and acceleration sampling. INTRSHP emits lines beginning with SURVEY followed by temperature, humidity, light, XYZ, radio, battery and voltage, with units. The console can also contain boot and driver messages. The printed PWR, F1/F2 and I/E markings surrounding the OLED on the **fixed** slope remain graphics. The PWR lamp is real.

## Parts to add

| Quantity | Part | Placement |
|---:|---|---|
| 1 | 76.2 × 63.5 × 1.6 two-layer FR4 | Door, component side toward keys |
| 5 | [TI PCF8574DW](https://www.ti.com/product/PCF8574), 16-pin wide SOIC, 1.27 pitch | Main U2/U3/U6, door U1/U2. PCF8574A uses other addresses |
| 6 | 100 nF ceramic, 0805 | Main C3/C4/C8/C9, door C2/C3 |
| 11 | Omron B3FS-1000P | Door SW1 through SW11 |
| 14 | 1 kΩ 0805 | Main R4–R15, door R4–R5 |
| 14 | Prewired low-current 0603 LEDs with insulated leads | Main D1–D12, door D1–D2. Choose visible output around 1 mA at 3.3 V through 1 kΩ |
| 1 | Four-way direct-solder flat flex | Main J10 to door J1 |
| 6 | M2.5 × 12 plastic tapping screws, head diameter ≤5 and height ≤1.2 | Door back through spacers and PCB to front bosses |
| 1 set | Thin translucent diffusion stock, opaque masking film, flexible cable strain relief | LED apertures and cable ends |

## Flex specification

Use straight-through solder tabs on 2.54 mm centers, one tab per 1.05 mm plated hole. The model assumes a **44.4 mm free span** between component faces, width 10.2 mm and thickness 0.15 mm. A nominal [50.8 mm four-way solder-tab FFC](https://www.digikey.com/en/products/detail/te-connectivity-amp-connectors/A9AAT-0402F/161515) illustrates the termination style. Verify actual tab dimensions, free span and dynamic bend specification with the supplier before ordering. A custom flex with compatible ends may be required. There is no ZIF socket.

| Main J10 | Door J1 | Signal |
|---|---|---|
| 1 | 1 | GND |
| 2 | 2 | SDA |
| 3 | 3 | SCL |
| 4 | 4 | Regulated 3.3 V |

With both component sides facing up, USB north and door open, pad 1 is on the left of both rows. The flex emerges from the **component side** of both boards. The gauge and battery harness connectors use different pin orders. Do not connect raw battery voltage here. Check all four paths and isolation before applying power. Disconnect battery and USB before changing a cable.

The neutral surface in [flex.py](mechanical/flex.py) uses paired cubic curves with fitted control points. The Blender sweep checks a 10.2 mm ribbon against the printed structures at 1° intervals. The smallest sampled radius is about 1.9 mm. This is a geometric feasibility check. Cable stiffness, tab strain, tolerances, fatigue life and the actual path under load still require testing. Use flex rated for repeated bending at the measured radius, and revise the slack and geometry if necessary. Keep stiffeners and solder wicking out of the bend. The cable carries power and data for the door and can serve additional low-power I²C devices with unique addresses once current and rise time are verified. Both displays remain on the main housing.

## Indicator wiring

Each D footprint is a pair of solder points for a remote LED. Pad 1 (rounded square) feeds the **anode** through the matching series resistor. Pad 2 goes to the expander sink. Fit LEDs behind translucent inserts cut to the window shape. Mask around each lamp and route thin insulated leads clear of plungers. Avoid stray light into the lux sensor. The render illustrates colors and positions.

| Board | LEDs in order | Expander | Display |
|---|---|---|---|
| Main | D1–D4 | 0x20 P0–P3 | ALPHA field, BETA spectrum, GAMMA recall, DELTA alert. Highest active state wins |
| Main | D5–D7 | 0x20 P4–P6 | Alternate page, HOLD, RF enabled |
| Main | D8 | 0x20 P7 | PWR on the slope |
| Main | D9–D10 | 0x21 P0–P1 | Red for low battery or alert, green otherwise |
| Main | D11–D12 | 0x21 P2–P3 | Heartbeat and USB CSV mode at the grille |
| Door | D1 | 0x25 P3 | Red flash beside EMRG |
| Door | D2 | 0x25 P4 | ID lit during recall or USB CSV mode |

On the Rev L main board, 0x21 P4–P6 read MODE, HOLD and RF. P7 enables the audio amplifier. The firmware leaves key bits high on write so the quasi-bidirectional ports can sense a press. Address 0x23 remains reserved for the light module. No additional pull-ups are fitted on the door.

## Assembly and checkout

1. Print eleven **Door key** parts, one **Door back** and the Rev L **Flip shield**. Use the Rev L housing and Rev K fascia. Check [the open and closed catches](mechanical/FIT.md). Fit the [magnet](ASSEMBLY.md#magnetic-wake) before installing the door PCB. Print the hollow shield open side up with face support as needed. The back prints outer side down. Check one cap before printing the set. The nominal key clearance is 0.3 per side with 0.1 rest gap to the actuator.
2. Populate the component side of both boards. Hand-solder each LED pair to the two exposed D lands after reflow. Secure insulated leads beside the lands for strain relief. Main expander pin 1 is upper left with USB up. For the door expanders, pin 1 is at bottom left with the hinge at the top. The LED pair D1 is near the hinge and D2 toward the beveled end. Install lamps from inside. Feed the ID leads through the small tunnel in the bevel. Keep wiring out of the PCB seating surfaces.
3. With power removed, thread the flex through both 15-wide openings between the hinge pairs before securing the boards. Solder from the reverse sides, add strain relief near each termination and keep the moving section free. Install the two short hinge pins. There is no full-width axle.
4. Insert the plungers from within the door. Use a removable strip of tape across the outside to retain them during fitting. Lower the PCB onto six front bosses. The rear plate spacers support the underside. Fit the six screws gently, check each key returns freely and remove the temporary tape. Cut the label islands separately. Cut through every lamp location on the opaque graphic layer.
5. Check the flex through the full fold with power disconnected. Reject any catching, buckling against an edge, strain at the solder tabs or unwanted key actuation. Check continuity while moving the door. Bench-test first on USB with the battery disconnected.
6. Test all eleven switches using the table, including multi-key release and long holds. Save distinct readings to both banks and verify wraparound, deletion and acknowledgement. Confirm each lamp in both states. Check radio and display stability while repeatedly operating the door and verify 3.3 V current and SDA/SCL rise times. Perform a representative cycle test before relying on the hinge in service.
