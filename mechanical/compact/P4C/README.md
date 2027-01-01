# P4C | Display and sensor retention review

**P4C is the earlier compact prototype. For the current tray, start with [the P4D guide](../P4D/README.md) and reuse the P4C door and gauges.** The 76.2 mm envelope and PCB layouts carry over. Use this set together. The front, nose, light and amp bridges and pilot test changed from the first P4C kit. Keep P4B parts separate. Shared STL names still begin with P4, so use the files inside this directory as a set.

[Blender model](P4C.blend) · [Bench video](../../../renders/P4C-assembly.mp4) · [Chapter list and full-bed part numbers](Video%20index.md) · [Print manifest](PolyLite%20PC/parts.csv)

## Changes and reasons

- The radar and camera now have a 1.30 mm divider with a wider supporting land. The previous 0.64 mm web sliced as a single line. Print the separate nose on its pointing end. The camera and ToF ports and seats move together by +0.70 mm in X. Their centers are now 12.7 and 28.2 mm.
- The OLED slides uphill into rails with 1.6 mm returns. A removable two-screw stop blocks the entrance. Remove it before sliding the OLED out. The TFT strap is 1.86 mm thick and now uses two screws. Moving it to Y −19.35 clears the Hall recess. Nominal rear gap is 0.25 mm.
- Four flat bridges replace eight flexible fingers. Posts set the height. Tightening further to remove play risks crushing a board or splitting a post. Three board straps have 0.75 mm relief. Verify actual solder joints, headers and connectors.
- The diagonal amplifier strap clears a screw head on the radar keeper that interfered with an earlier post position. The amplifier center is now at (−22.8, 35.50, 12.60) mm. The SHT31 and vents moved 3 mm left to X 10. Two indicator openings moved to X −6.1 to clear a boss. Check light-pipe alignment.

## Print and inspection order

Estimates use the saved MK3S+ projects with PolyLite PC, 0.4 mm nozzle and 0.20 mm layers. Organic supports are enabled where needed. Keep the saved orientations. The three assembly trials in the video follow an additional screw test.

| Project | Material / time | What to test |
|---|---|---|
| [00a pilot trial](PolyLite%20PC/00a%20P4C%20pilot%20trial.3mf) | 5.19 g / 46 min | Test both post shapes with the actual screws and three identical bridges. |
| [00c nose](PolyLite%20PC/00c%20P4C%20nose%20assembly.3mf) | 11.55 g / 1 h 29 | Seat radar 3, camera 4 and depth 5 in loose nose 1 from the rear. Bring leads out before fitting keeper 2. |
| [00 retention](PolyLite%20PC/00%20P4C%20retention%20trial.3mf) | 13.90 g / 1 h 59 | Slide OLED 2 into 1 and fit stop 8. Seat TFT 4 in 3 and fit strap 5. Try door tabs 7 in 6. |
| [00b crown](PolyLite%20PC/00b%20P4C%20crown%20trial.3mf) | 33.42 g / 4 h 55 | Use front 1, OLED 8 and stop 9. Use the loaded 00c nose or nose 7 and keeper 2 with your modules. Fit light 3 + 10, amp 4 + 11, humidity 5 + 12 and speaker 6 + 13. |
| [01 body](PolyLite%20PC/01%20P4C%20body.3mf) | 102.81 g / 14 h 27 | Includes nose 03 and retainers 04–08. |
| [02 door and keys](PolyLite%20PC/02%20P4C%20door%20and%20keys.3mf) | 60.46 g / 8 h 34 | Check key travel, hinge clearance and door closure. |
| [03 gauges and brackets](PolyLite%20PC/03%20P4C%20fit%20gauges%20and%20brackets.3mf) | 45.08 g / 4 h 59 | Use with 01 and 02 for the full dry fit. |

Inspect the divider for gaps, rails for sag, bridge faces for curl and post roots for cracks after support removal. Stop if any gauge needs levering. Repeat installation and removal before moving to real parts. Check the assembly upside down for loose modules. A coupon can miss warping on the full body.

### Screw trial and hardware

One, two and three center holes identify 1.64, 1.74 and 1.84 mm pilots respectively. Each row pairs a Ø4.54 mm round post with a Ø4.20 mm round post. **Only 1.64 mm is in the current body.** Start by hand with the selected M2 screw through a 2.2 mm bridge. Seat, back out and reseat. Reject whitening, splitting, bulging, a spinning thread, bottoming or a lifted bridge. If a different pilot works better, revise and reslice before the body print.

The rear amplifier post is now round. Its Ø4.20 mm section leaves 1.28 mm of radial material around the pilot, up from about 0.70 mm at the old flat. The right-hand test post represents this section. Actual base support and sideways loads differ. Support the post during fitting and avoid lateral force.

**26 modeled fastening locations, up from 15.** Eight M2.5 cover the case (4), main board (2) and door (2). Eighteen M2 cover the IMU through-bolts (2), TFT (2), OLED (2), nose keeper (2), nose tabs (2) and auxiliary bridges (8). The ribbon shoes still use bond pads.

Bench candidates are M2 × 4 for TFT, × 5 for OLED, nose keeper and recessed nose tabs, and × 6 for auxiliary bridges. Confirm actual under-head length, thread form and blind depth before tightening. The model assumes retainer heads up to Ø3.8 × 1.42 mm and bridge holes Ø2.32 mm. No torque or repeated service rating has been established.

## Installation and functional checks

1. Fit displays with the front open. Keep flex tails out of the seats and check for clearance under the stops. Verify no load on glass and no obscured display edges.
2. Assemble the nose separately as on 00c. Slide the loaded nose toward the hinge into the front. Fit both tab screws from above before adding any auxiliary modules.
3. Center the BH1750 under its port. The 14 × 12 mm gauge and port moved to X −23.73, Y 38.15. The side guides now allow about **0.34 mm per side**. Measure the real board and pocket. Stop if it binds. Route its wires before fitting the amplifier. Remove the amplifier first for service.
4. Fit the SHT31 under the three slots and check airflow. Face the speaker toward the side grille. The L-shaped keeper must contact only its rigid frame. Check audio for rubbing or buzz.
5. Before closing, inspect the actual lead exits, flex bend, plug access, battery space and screw tips. Close by hand with no force from the screws. Reopen to inspect for pinching. Check key return, magnet polarity, Hall wake/sleep, FFC motion, camera corners, radar response and all 64 ToF zones. Reverse the installation order for service.

The camera bore has 0.75 mm radial clearance over the lens envelope. The 11.4 mm ToF window gives about 0.72 mm horizontal margin per side if a 45° cone starts at the edges of the entire 6.4 mm package and travels 4.3 mm. Actual pupils are smaller. Test edge clipping and crosstalk through the final window. **Firmware alignment remains open.** The compact CAD spacing is 15.5 mm. The default in main/registration.hpp used by main/head.hpp is 18 mm. Mechanical centers alone cannot determine optical calibration. Use tools/calibrate.py with the assembled unit before relying on the overlay. Firmware is unchanged.

## Seated cable review

[Harness Blender file](Harness.blend) · [Installed modules](Harness.png) · [Cable routes with modules hidden](Routes.png)

The housing is hidden for inspection. Use Alt-H in Blender to reveal hidden geometry. The standalone routing model shows the crown and main board connections. The film focuses on mechanical access.

- Run radar up the outer left wall clear of the amplifier screw. Take ToF across the middle and approach from inside the speaker post line. Keep the camera ribbon forward of the SHT31.
- Bring OLED leads around the inside of the stop and keep the light leads clear of the amplifier edge. Pass the speaker pair on the hinge side of the XIAO. Keep battery leads between the end stops.
- The static mesh check examines 19 lead curves and 13 camera ribbon segments. It compares surface intersections with a list of expected endpoint parts and checks pairs except adjacent segments of the same ribbon. The revised routes passed, including the modeled retainer head envelopes.
- This checks nominal routing space. The endpoints on unpopulated PCB gauges are approximate. Some leads end just above their pads. The camera ribbon is a schematic strip with lateral offset. Confirm the real flex shape, reach, connector exits, strain relief and bend limits. Verify cable slack throughout closure and service by hand. The test does not establish minimum separation, conductor lengths or electrical continuity.

## Evidence and limits

- The 16 retainer bores passed a mesh ray check at 32 angles for the candidate lengths. The smallest nominal bottom clearance was 0.90 mm at the nose keeper. The shortest nominal depth into plastic was 2.14 mm at the TFT. The check samples the clearance hole at 1.05 mm radius and the pilot at center and 0.75 mm radius. Thread strength and printed hole sizes still require the coupon.

- All 37 STL meshes passed connectivity and directed-edge checks. The model build reported no static conflicts and checked 165 sampled hinge and ribbon poses.
- All 23 insertion checks passed, including the two keeper heads moving with the loaded nose. The OLED travels 20 mm in each of Y and Z. Nose components travel 24 mm in 0.1 mm steps, the loaded nose travels 24 mm in 161 poses and the auxiliary parts travel 32 mm in 161 poses. The mesh test allows a 0.012 mm inset. A straight Ø4 × 42 mm driver probe cleared the 16 M2 retainer sites.
- The closure check includes retainer heads, two main board heads and IMU hardware. It sampled 81 poses over 20 mm. It excludes loose wires, the door, ribbon and screw shafts. The film illustrates the bench sequence. Neither the film nor the sampled checks prove a fully wired build.
- All seven projects sliced. [Nose toolpaths](Nose%20paths.png) show three tracks across the divider, about 0.45 / 0.486 / 0.45 mm wide at the sampled section. Checked layers at 6.2, 6.8, 7.2 and 7.6 mm. The nose needs no supports. [Crown toolpaths](Crown%20paths.png) show the supported coupon. No physical print, heat, fatigue or drop test has been performed.

### First sampled contact in mm

Each column is a separate translation in 0.05 mm steps. Contact may occur before the reported step. OLED axes are across, uphill and normal. TFT starts 0.12 mm off its bezel. These results bound straight travel only. Twisting, rattling and loads on real components require bench tests.

| Gauge | −X | +X | −Y | +Y | −Z | +Z |
|---|---:|---:|---:|---:|---:|---:|
| TFT | .25 | .25 | .25 | .25 | .15 | .15 |
| OLED | .30 | .30 | .35 | .30 | .30 | .20 |
| Radar | .40 | .30 | .45 | .25 | .30 | .30 |
| Camera | .25 | .25 | .20 | .20 | .25 | .25 |
| ToF | .30 | .25 | .25 | .20 | .30 | .30 |
| BH1750 | .35 | .35 | .35 | .35 | .30 | .10 |
| MAX98357A | .35 | .35 | .35 | .25 | .30 | .10 |
| SHT31 | .35 | .35 | .35 | .20 | .30 | .10 |
| Speaker | .30 | .35 | .35 | .35 | .30 | .10 |
