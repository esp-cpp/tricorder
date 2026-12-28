# Rev K sensor trial

See the [S3 dry assembly kit](DRAFT.md) for the board diagram, full-size templates, populated board dummies and print order. The [hinge plate](fit/Hinge%20trial.3mf) contains the right corner, Hall sections and one door key.

Download the [eight-piece trial plate](fit/Sensor%20trial.3mf) or use the separate STLs below. The 3MF arranges the parts on an 86 × 69 mm footprint with the countersinks and insert bore facing up. Center the group on the bed and review bridges, first-layer contact and supports in your slicer. The file contains geometry only. You can print just the insert trial first.

Print at 100% in mm with the same material and settings planned for the fascia. Use 0.12–0.16 mm layers around the small holes. Do these tests before committing to a full shell.

1. **Test one insert.** Print the [single boss](fit/Insert%20trial.stl) with its blind bore up. The Ø3.94 boss has a Ø2.26 pilot, 3.8 deep. Trial a 3 mm long M1.6 brass heat-set insert with an outer diameter around 2.5. These are design targets. Check the insert supplier's pilot and minimum wall requirements and adjust the CAD for your hardware. Reject splitting, swelling, loose threads or a proud rim.
2. **Print the [crown section](fit/Crown%20Fascia.stl)** and one of each part below. Put the flat bearing faces of the plates on the bed, countersinks up. The blanks copy board outlines and major component envelopes. They omit leads, solder tails and delicate optics.
3. **Fit all three blanks together.** Install six inserts just below flush, then the plates. Use six M1.6 × 4 mm overall length slotted flat-head screws with 90° heads up to Ø3.1. Each plate has Ø1.9 clearance and a Ø3.4 countersink. Expect about 2.4 mm thread engagement. Check that each head sits recessed without bottoming the screw or bending the plate.
4. **Change one blank at a time.** Check access with your actual tool, withdraw the plate and blank 12 mm and reseat them several times. Check for loose inserts, cracks and movement. Repeat with real unpowered modules and harnesses using the [service guide](../SENSORS.md#sensor-retention). The coupon omits the lower enclosure and cannot validate the entire USB, driver or wiring envelope.

| Position viewed from inside | Dummy module | Production plate |
|---|---|---|
| Left | [Radar](fit/Radar%20blank.stl) | [Radar keeper](print/Radar%20keeper.stl) |
| Center | [Camera](fit/Camera%20blank.stl) | [Camera keeper](print/Camera%20keeper.stl) |
| Right | [ToF](fit/ToF%20blank.stl) | [ToF keeper](print/ToF%20keeper.stl) |

## Rev L hinge and magnet trials

Use the Rev L housing **and** Rev L flip shield. The axle and fascia are unchanged. Two 8° stop faces set the keypad 16° above flat at full opening. This 164° target is a visual estimate from the [TR-580 replica profile](https://factoryent.com/products/star-trek-tr580-mark-vii-medical-tricorder-limited-edition-prop-replica), subject to a physical fit trial. The mating faces separate and face outward when closed. A 17.2 mm center lane clears the flex.

![Open profile](../renders/detail-rest.png)
![Closed stop faces](../renders/detail-heel.png)

[Assembly movie](../renders/assembly.mp4) · [Trial sections](fit) · [Full parts](print)

Print at 100% in millimetres with the same nozzle, material, seam strategy and scaling as the final case. Start with 0.16–0.20 mm layers in PETG. Keep supports out of the magnet pockets. A 0.2 mm radial allowance is included. Do not force a tight magnet into a print.

## Start small

1. **Right Housing, Right Fascia and Right Flip shield** are matching sections from the actual parts. None is wider than 35 mm. Print the housing cut base down, fascia on its flat underside and shield on its rear rim using local supports for bridges. Try the fascia screw at X 37, Y −52 and one 2 × 26 mm smooth pin through the three barrels. The nominal bore is 2.44 mm. Remove burrs and check free motion before fitting magnets. Hold the cut pieces in registration with a clamp. The single surviving housing screw alone allows rotation.
2. **Right Door back** is optional. Check the corner spacer, screw, PCB clearance using a 1.6 mm scrap and the wire exit. Try one [Door key](print/Door%20key.stl) in the EMRG guide. Ensure it returns without scraping.
3. **Hall Fascia and Hall Flip shield** test the sensor recess, lead relief and small Ø4 magnet. Align the pocket centers with the outside skins facing each other, separated by a 2.3 mm nonmagnetic spacer. Check U5 on a meter before using adhesive. These independent sections omit the other magnets. Repeat the check in the finished case.

## Polarity and seating

All nine discs are axially magnetized. Mark poles with a reference magnet. Coordinates use the flat manufacturing datum of each part. USB is toward +Y. The assembled Blender model rotates the door 16° about the pin axis. The two stop heights below use the common mating plane before the 8° cuts. Test attraction and the Hall signal before potting. Use a thin epoxy bond and secure the magnets against ejection. Keep loose magnets away from children.

| Location | Quantity and size (mm) | North face points toward |
|---|---|---|
| Raised fascia lands, X ±38, Y −42.5 | 2 × Ø6 × 2 | +Z, outward |
| Door closure seats, X ±38, Y −82.5 | 2 × Ø6 × 1.5 | −Z, into the door toward its PCB |
| Stops under hinge, X ±21, Z 6.5 | 2 × Ø8 × 1.5 | Normal to bevel, into the housing |
| Matching door edge, X ±21, Z 6.5 | 2 × Ø8 × 1.5 | Normal to bevel, outward toward the housing |
| M1 in door behind artwork, X 33, Y −111 | 1 × Ø4 × 1 | −Z, toward its PCB |

The open detent section, viewed along the hinge axis, reads **door [S N] · [S N] housing**. Both pairs sit below the axle. They pull the door onto the stop faces while the center stays clear for the FFC. The two raised catches near the sides align when the shield folds shut. Trim graphics locally where they reach the lands.

Allow about 0.1 mm of adhesive behind each magnet. Keep the discs recessed. Nominal pole gaps are 0.35 mm open and 0.85 mm closed. The model allows 0.06 mm between stop faces at 164°. Trial-fit bare and check both shoulders bear evenly with transfer paper. Shim only as measured. Try 0.6 mm bumpers on the closure lands. Verify the door rests at the intended angle, never loads the discs directly and clears every key when folded. Use nonmagnetic pins and nearby fasteners where possible.

## Holding test

The [retention calculation](retention.py) assumes coaxial, uniformly magnetized cylinders in free space at 1.30 T. Nominal paired holding torques are 0.145 N·m open and 0.138 N·m shut. Adding 0.30 mm to the pole gaps at 1.25 T gives approximately 0.105 and 0.104 N·m. These ideal estimates exclude tilt, lever flex, cable spring torque, adhesive failure and shock.

A 120 g panel with its center of gravity 45 mm from the hinge needs 0.053 N·m under gravity. On **one** right-hand trial, pull perpendicular to the panel at 20 mm from the axle with a small force gauge. A 1.33 N release force corresponds to half this static requirement. Target at least 2 N on this sample for margin. Support the cut shell, pull slowly and record both positions. If the panel releases early, check polarity, gap, parallel seating and pin play before changing magnets. Never use a loose stack of discs.

On the full build, weigh the complete door and measure its balance point. Check that the measured release torque exceeds the actual mass × 9.81 × balance distance in SI units plus cable torque. Test facing down, inverted, repeated cycles, a normal key press against the stops and a slow closure. Verify a single sleep and wake, including while audio plays. The small test sections cannot qualify the full assembly.

## Rebuild

Regenerate the STL sections with the commands in the [project README](../README.md). For a fresh movie, use an empty build/frames-depth folder. The renderer resumes existing frames. From the repository root run the following with Blender 5.3, Pillow, imageio-ffmpeg and Arial Bold, Arial and Consolas Bold available.

~~~sh
python mechanical/trial_plate.py
blender -b mechanical/Tricorder.blend --python-exit-code 1 -P mechanical/service.py
blender -b mechanical/Tricorder.blend --python-exit-code 1 -P mechanical/assembly.py
blender -b mechanical/Tricorder.blend --python-exit-code 1 -P mechanical/camera_detail.py
blender -b mechanical/Tricorder.blend --python-exit-code 1 -P mechanical/sensor_detail.py
blender -b mechanical/Tricorder.blend --python-exit-code 1 -P mechanical/electronics_detail.py
blender -b mechanical/Tricorder.blend --python-exit-code 1 -P mechanical/imu_detail.py
python mechanical/movie.py
~~~

The 2 min 05 s movie shows the two PCBs starting at 00:02. The bridge, module, screws, nuts and cable are installed from 00:10 to 00:30. Battery clearance follows at 00:32 and the Sense camera stack at 00:42. Forward wiring follows the keeper service demonstrations at 01:26. The last section shows the center ribbon, closed stop faces and open angle. Follow the [assembly guide](../ASSEMBLY.md) for cable threading, polarity and installation order. The 1.2 mm J10 tails are placeholders. Verify actual solder, insulation and cell expansion space before fitting a real battery.
