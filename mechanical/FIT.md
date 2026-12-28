# Rev J sensor trial

Print the [crown section](fit/Crown%20Fascia.stl), [camera spacer](print/Camera%20spacer.stl) and [radar spacer](print/Radar%20spacer.stl). Print two copies each of [Camera keeper](print/Camera%20keeper.stl), [Radar keeper](print/Radar%20keeper.stl) and [ToF keeper](print/ToF%20keeper.stl) with the L profile flat on the bed. Test both legs over the real PCB edges without glue. Follow the [dry-fit checks](../SENSORS.md) before committing to a full fascia. The crown section omits the lower housing and cannot check the entire USB plug or board stack.

## Rev G hinge and magnet trials

[Assembly movie](../renders/assembly.mp4) · [Trial sections](fit) · [Full parts](print)

Print at 100% in millimetres with the same nozzle, material, seam strategy and scaling as the final case. Start with 0.16–0.20 mm layers in PETG. Keep supports out of the magnet pockets. A 0.2 mm radial allowance is included. Do not force a tight magnet into a print.

## Start small

1. **Right Housing, Right Fascia and Right Flip shield** are matching sections from the actual parts. None is wider than 35 mm. Print the housing cut base down, fascia on its flat underside and shield on its rear rim using local supports for bridges. Try the fascia screw at X 37, Y −52 and one 2 × 26 mm smooth pin through the three barrels. The nominal bore is 2.44 mm. Remove burrs and check free motion before fitting magnets. Hold the cut pieces in registration with a clamp. The single surviving housing screw alone allows rotation.
2. **Right Door back** is optional. Check the corner spacer, screw, PCB clearance using a 1.6 mm scrap and the wire exit. Try one [Door key](print/Door%20key.stl) in the EMRG guide. Ensure it returns without scraping.
3. **Hall Fascia and Hall Flip shield** test the sensor recess, lead relief and small Ø4 magnet. Align the pocket centers with the outside skins facing each other, separated by a 2.3 mm nonmagnetic spacer. Check U5 on a meter before using adhesive. These independent sections omit the other magnets. Repeat the check in the finished case.

## Polarity and seating

All nine discs are axially magnetized. Mark poles with a reference magnet. Directions below refer to the open Blender model with the electronics visible, USB toward +Y and the user-facing surfaces toward +Z. Test attraction and the Hall signal before potting. Use a thin epoxy bond and secure the magnets against ejection. Keep loose magnets away from children.

| Location | Quantity and size (mm) | North face points toward |
|---|---|---|
| Raised fascia lands, X ±38, Y −42.5 | 2 × Ø6 × 2 | +Z, outward |
| Door closure seats, X ±38, Y −82.5 | 2 × Ø6 × 1.5 | −Z, into the door toward its PCB |
| Stops under hinge, X ±21, Z 6.5 | 2 × Ø8 × 1.5 | +Y, into the housing |
| Matching door edge, X ±21, Z 6.5 | 2 × Ø8 × 1.5 | +Y, outward toward the housing |
| M1 in door behind artwork, X 33, Y −111 | 1 × Ø4 × 1 | −Z, toward its PCB |

The open detent section, viewed along the hinge axis, reads **door [S N] · [S N] housing**. Both pairs sit below the axle. They pull the door onto the stop faces while the center stays clear for the FFC. The two raised catches near the sides align when the shield folds shut. Trim graphics locally where they reach the lands.

Allow about 0.1 mm of adhesive behind each magnet. Keep the discs recessed. Nominal pole gaps are 0.35 mm open and 0.85 mm closed. Fit approximately 0.15 mm wear film on the flat stop faces and 0.6 mm thin bumpers on the closure lands, adjusting for print and adhesive thickness. Verify the door stops level, never loads the discs directly and clears every key when folded. Use nonmagnetic pins and nearby fasteners where possible.

## Holding test

The [retention calculation](retention.py) assumes coaxial, uniformly magnetized cylinders in free space at 1.30 T. Nominal paired holding torques are 0.145 N·m open and 0.138 N·m shut. Adding 0.30 mm to the pole gaps at 1.25 T gives approximately 0.105 and 0.104 N·m. These ideal estimates exclude tilt, lever flex, cable spring torque, adhesive failure and shock.

A 120 g panel with its center of gravity 45 mm from the hinge needs 0.053 N·m under gravity. On **one** right-hand trial, pull perpendicular to the panel at 20 mm from the axle with a small force gauge. A 1.33 N release force corresponds to half this static requirement. Target at least 2 N on this sample for margin. Support the cut shell, pull slowly and record both positions. If the panel releases early, check polarity, gap, parallel seating and pin play before changing magnets. Never use a loose stack of discs.

On the full build, weigh the complete door and measure its balance point. Check that the measured release torque exceeds the actual mass × 9.81 × balance distance in SI units plus cable torque. Test facing down, inverted, repeated cycles, a normal key press against the stops and a slow closure. Verify a single sleep and wake, including while audio plays. The small test sections cannot qualify the full assembly.

## Rebuild

Regenerate the STL sections with the commands in the [project README](../README.md). For a fresh movie, use an empty build/frames-depth folder. The renderer resumes existing frames. From the repository root run the following with Blender 5.3, Pillow, imageio-ffmpeg and Arial Bold, Arial and Consolas Bold available.

~~~sh
blender -b mechanical/Tricorder.blend --python-exit-code 1 -P mechanical/assembly.py
blender -b mechanical/Tricorder.blend --python-exit-code 1 -P mechanical/camera_detail.py
blender -b mechanical/Tricorder.blend --python-exit-code 1 -P mechanical/sensor_detail.py
python mechanical/movie.py
~~~

The camera stack is isolated at 00:10. The annotated internal view appears at 00:18 followed by the keeper installation at 00:23, wiring at 00:29 and the finished sensor end at 00:41. The film illustrates assembly groups and the hinge motion. Follow the [assembly guide](../ASSEMBLY.md) for installation order, cable threading and magnet bonding.
