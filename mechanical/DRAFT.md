# S3 dry assembly kit

[Board guide and paper templates](Board%20guide.pdf) · [Hinge trial](fit/Hinge%20trial.3mf) · [Sensor trial](fit/Sensor%20trial.3mf) · [Interior trial](draft/Interior%20trial.3mf)

![Board diagram](board-guide.png)

Use the Rev M carrier and Rev L door in the Rev L housing and shield with Rev K fascia. These are the **two custom boards**. The XIAO Sense kit includes the processor module, Sense expansion board, camera and antenna. Add two displays, the five sensor breakouts (temperature/humidity, light, nine-axis IMU, radar and ToF), an audio amplifier and a fuel gauge. The Hall switch, speaker, cell, switch, lamps and keys are individual parts. No P4 hardware is needed.

## IMU trial

Print the [small plate](draft/IMU%20trial.3mf) once, at 100%. It contains the [carrier section](draft/IMU%20carrier%20mock.stl), [Motion mock](draft/Motion%20mock.stl) and [IMU bridge](print/IMU%20bridge.stl). The last two also appear in the interior plate. Print the bridge seat down with both feet up. Check supports under the solid plug ends. The sockets on the dummies are solid. Lay a 45 mm piece of flexible cord between the exits to check routing.

Follow the [assembly steps](../SENSORS.md#fit-and-service) with the two fasteners. Reject rocking, deflection, contact between arms and ICs, blocked plug access or a screw tip touching another part. Repeat with the full interior and TFT. The small section checks the fasteners and stack height only. Verify the actual cable with unpowered boards before powering the instrument.

## What to print

All dimensions are millimetres. The 3MF files contain separate objects and no printer settings. Select one part in the slicer to print it alone. Use 100% scale. A 0.4 mm nozzle with 0.16–0.20 mm layers and three walls is a reasonable first draft. Keep the production material and extra walls around threaded features for meaningful fit tests. Inspect overhangs, holes, USB lip, hinge knuckles and the underside of the switch slider before slicing. Keep supports out of blind bores. Do not scale down to fit the bed.

| Stage | Files | What to check |
|---|---|---|
| Paper first | Sheet 4 of [Board guide](Board%20guide.pdf), A4 landscape, actual size | Check the 50 mm line. Compare board outlines, mounting centers, connector orientation, battery and display positions. |
| Hinge and latch | [7 objects](fit/Hinge%20trial.3mf) | Right housing, fascia, shield, back, one key and both Hall sections. Supply one 2 × 26 pin, one M2.5 × 8 case screw, a 1.6 mm PCB scrap and clamps. See [fit details](FIT.md). |
| Forward sensors | [8 objects](fit/Sensor%20trial.3mf) | Try the insert boss first. Fit all three blanks with their own plates in the crown. Check independent removal. |
| IMU only | [3 objects](draft/IMU%20trial.3mf) | Cropped carrier, production bridge and Motion mock with plug envelopes. Supply two M2 × 10 screws and two M2 nuts. |
| Interior | [13 objects](draft/Interior%20trial.3mf) or [individual STLs](draft) | Approx. 155 × 165 mm before brim. Start with Main, Door and Cell. The remaining ten pieces test module clearances. |
| Full draft | [Production STLs](print) using draft settings | Print one Housing, Fascia, Flip shield, Door back and Audio cradle. Add three Key 1 and eleven Door key copies. Reuse the three sensor plates and sensor blanks. The earlier cropped coupons do not replace the full shell. |

The interior pieces deliberately replace electronics with **rigid, unpowered stand-ins**. Do not install a real cell, power the mock-up or force it closed. Mock switch tops sit at rest and cannot click. Remove the mock PCB when checking free plunger movement. The mock USB port is solid and only checks the metal envelope, not plug insertion. The XIAO stack is filled below the boards and the head plugs and both QT ends are represented by fixed blocks. Check actual solder tails, wire bends, component tolerances and plug removal with unpowered hardware before ordering a batch.

## Dry assembly and cable checks

![KiCad board positions](board-layout.png)

1. Fit the 36 × 60 × 7 cell block into the lower bay, gauge above it with the two raised JSTs facing the carrier, then switch at the right slot. Rehearse wires from J6 to the gauge, J7 to the second JST, J8 to the slider and J9 to the XIAO underside. Keep them away from screw bosses, through-hole tails and the pack. J10 is the only remaining plated termination over the nominal cell. Include its solder tails, flex and insulation. To explore an 8.5 mm envelope, add a measured 1.5 mm card shim across the dummy only and check for contact without tightening the screws. A rigid block cannot establish cell expansion clearance. Keep the 7 mm cell specification pending physical tests.
2. Secure the Motion mock on the bridge using the small trial procedure, then fit the main mock with the tall camera socket at the USB end. Fit the door mock with J1 toward the hinge. Verify all six mounting holes per board align without bowing. The mock boards have six 2.8 mm case holes per board, two additional 2.3 mm bridge holes on Main and enlarged 1.3 mm holes on direct wire pads for scrap wire. Use tape at the tops of the J12 and J13 blocks. Identify positions from sheet 2, not from printed text. The original coordinates are in [board_pads.csv](board_pads.csv), measured right and down from the top left of each PCB, component side up.
3. Cut a paper strip 10.2 mm wide. Mark **44.4 mm free between component faces** plus attachment tabs. Thread the two openings before seating the boards. Tack the ends over J10 and door J1, both pad 1s to the left. Try both hinge pins. Keep loops, LED tails and adhesive out of the sweep. Check opening, closing and stop engagement without pulling or crushing the strip. Paper proves routing only. Try the real flex for bend radius, stiffness, tab strain and continuity.
4. Fit the forward blanks and plates. Use five strands for J12 along the left wall and four for J13 over the amplifier behind the camera. The lead lengths in [SENSORS.md](../SENSORS.md) exclude service slack. Use a 12 mm wide strip for the camera tail. Check the 12 mm sideways offset against the stock cable without creasing it. Keep the antenna clearance and optical openings free.
5. Position the TFT block under the square opening and OLED block under the slope. The Motion block represents the Adafruit 4554 on the screw-fastened bridge over U2/U6, Light is BH1750 and Humidity is SHT31. Use removable shims and tape for temporary locations. Lay the seven J5 conductors flat with the J11 enable pair beside them. Check the TFT against the PCF bodies. About 3.75 mm nominal space remains where their footprints overlap. Test with actual insulated leads. Reroute bundles around this area. Leave the J10 flex lane clear.
6. Seat the amplifier and speaker blanks in the audio cradle. U4 has seven power/control leads plus two output returns. LS1 carries both outputs to the speaker. Route the speaker pair together. Trial-fit the full main and door key sets, the three U5 leads and all 14 indicator pairs, including the door ID channel. Check shaft alignment without pressing on rigid dummy switches.
7. Lower the fascia without screws first. Check that it seats under light finger pressure, then try the fasteners and hinge again. Reopen it far enough to unplug the simulated looms and clear the speaker. Record slack and mark cut lengths only after the service test. If it binds, isolate one bundle at a time and recheck the stack.

## What the digital tests cover

The dry-fit check reimports the twelve full assembly dummies and the printed bridge. It compares their surfaces to one another, selected modeled components, head leads, camera ribbon and shell surfaces. It offsets the shell mesh inward 0.035 mm along vertex normals for the interference screen to tolerate designed surface contacts. It tests the free ribbon between its attachment points at 1° steps over 164° of travel against the two mock PCBs and the main lamp bodies. This does not validate printed tolerances, assembly access, cable fatigue, electronics or every wire. Only the two head looms, QT cable, camera allowance and door ribbon have modeled paths. The other routes in the guide are proposals for the physical mock-up.

For contributors, run from the repository root after generating the production parts and fit sections. Use KiCad Python for the first command, Blender 5.3 for geometry, and Python with ReportLab and PyMuPDF for the PDF.

~~~sh
python mechanical/board_map.py
blender -b mechanical/Tricorder.blend --python-exit-code 1 -P mechanical/dry_fit.py
python mechanical/trial_plate.py
python mechanical/check.py
blender -b mechanical/Tricorder.blend --python-exit-code 1 -P mechanical/check_draft.py
python mechanical/board_guide.py
~~~
