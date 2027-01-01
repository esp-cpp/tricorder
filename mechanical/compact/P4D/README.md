# P4D · 76.2 mm compact tricorder

**Use this revision for a mechanical dry fit.** It keeps the P4C outer envelope, screen locations, camera, hinge, XIAO ESP32-S3 Sense and compact KiCad boards. P4D changes the inside of the rear tray, replaces two idealized cable paths with six individual leads and adds four removable printed retainers. No additional screws. P4D is a mechanical revision code.

[Fit assembly](P4D.blend) · [Exploded loop](../../../renders/P4D-exploded-loop.mp4) · [Animation source](P4D%20loop.blend) · [Print manifest](PolyLite%20PC/parts.csv)

![Battery saddles and keyed fuel gauge retainers in orange](Retention.png)

## What to print

| Order | PrusaSlicer project | Use |
| --- | --- | --- |
| First | [00d P4D retention trial](PolyLite%20PC/00d%20P4D%20retention%20trial.3mf) | Seven pieces, no supports. 10.71 g and 1 h 15 min. |
| Body | [01 P4D body](PolyLite%20PC/01%20P4D%20body.3mf) | Replaces 01 P4C. Thirteen pieces, 107.67 g and 15 h 08 min. Organic supports on tray and front only. |
| Door | [02 P4C door and keys](../P4C/PolyLite%20PC/02%20P4C%20door%20and%20keys.3mf) | Unchanged. Reuse if printed. |
| Gauges | [03 P4C fit gauges and brackets](../P4C/PolyLite%20PC/03%20P4C%20fit%20gauges%20and%20brackets.3mf) | Unchanged. Includes the full pack and main PCB dummies. |

Estimates are from local PrusaSlicer exports with the existing PolyLite PC Transparent MK3S+ profile, 0.4 mm nozzle and 0.20 mm layers. Both new projects sliced without reported path conflicts. Check the printer, filament, sheet and support preview when opening. No printer commands were sent. Keep P4C parts together. For a P4C retrofit print just 01 items **1 and 9–13**. Keep items 2–8. The older tray lacks the new guide lands. The [prior pilot trial](../P4C/PolyLite%20PC/00a%20P4C%20pilot%20trial.3mf) still applies to the screw posts.

## Dry fit and service

1. On 00d, put pack section 2 in saddle 1. Add a 0.5 mm shim below and 0.4 mm insulating-sheet substitute above to reproduce the nominal stack. Lower bridge 3 between the two pairs of guides. Its shoulders should sit on the side fences with about 1 mm of air above the top shim. Check both sides for curl or rocking.
2. Put gauge dummy 5 into pocket 4. Slide retainers 6 and 7 down vertically with the two lips facing inward and the offset top stops toward the hinge on the full tray. They should lift out without bending. The separate coupons have no upper stop. Reject fused gaps, cracked guide roots, or parts that need prying.
3. For the full tray place the hinge toward you. Use 03 items 3 and 1 for the pack and carrier. Fit the liner substitute, 36 × 60 × 7 mm pack dummy, top sheet substitute and 01 item 13 (25.7 × 20.3 × 1.6 mm gauge). Check wire exits with loose mock leads. The connector bodies in Blender do not print with the dummy. Keep the harness clear of all four seats.
4. Lower 01 items 9 and 10 at the two pairs of guides and keys 11 and 12 at the gauge. Both bridge shoulders sit on plastic. Check all four stops with a straightedge along the board supports. Nominal top clearance is 0.30 mm. Reject raised stops or a bowed carrier. The seated main board limits upward movement. The keys alone do not snap in. Lift the carrier first to service.
5. Follow [P4C](../P4C/README.md) for upper assemblies. Load the nose before fitting the auxiliary modules. Verify leads and connectors with the shell open. Close without pulling the halves together with screws. Check for movement, pinching, key return and hinge travel, then reopen for inspection.

## Review evidence

- [KiCad Main](../P3/Main/Tricorder.kicad_pro) and [Door](../P3/Door/Tricorder.kicad_pro) retain the original schematic and layout. KiCad 10 reported zero ERC messages, DRC violations and unconnected pads under the saved rules. See the reports in [checks](checks/), including ignored checks.
- Blender sampled seven vertical insertion paths at 121 positions each over 24 mm. This covers the two bridges, two gauge keys, pack, gauge PCB and bare carrier relative to the affected parts. The surface tests allow 0.016–0.018 mm inset for mating contacts. No unexpected intersections appeared.
- The new parts clear the 68 through-hole tail envelopes derived from the main KiCad drill centers (Ø2.1 mm, 2 mm projection). J6 and J7 approach the six corresponding tails. The cable study models 36 objects including the segmented camera ribbon. After widening the J6 fan-out each of the six leads could move independently in each cardinal direction in 0.025 mm steps through 0.50 mm without touching the tray, retainers or another modeled wire. This is a sensitivity check, with a 0.012 mm mesh inset. Actual module terminals, wire slack and deformation remain to be measured.
- In the independent translation probe the keys and saddles met the carrier at the first sample above 0.30 mm. Nominal lateral gaps are 0.35 mm at the gauge and 0.40 mm at the saddles. The pack has about 1 mm end play each way. Verify the tolerance stack and rattle on a print. A moving key and moving board together can have more play than the single-part simulation.
- The hinged door and [35 mm moving span](../P3/route.py) of the nominal 51 mm FFC cleared the changed lower assembly in 165 poses from 16° through 180°. The test models a nominal cable, without manufacturing variation or fatigue. All eight exported STL files passed directed edge and connected-component checks.
- The loop is an exploded illustration. Wiring retracts or disappears after opening, finishes and legends are illustrative, and board populations are simplified. Both displays use a frame from the WebAssembly simulator. Use the fit assembly and the dry-fit order above for mechanical work.

## Before a powered prototype

Use plastic dummies for this revision. The 1 mm nominal gap is a geometric measurement only. Final pack choice, dimensional tolerance, swelling allowance, protection, insulation, wire restraint, charging and thermal behavior remain unverified. Check the real solder ends and connector heights. The gauge lead ends are routing references. Confirm pin order and connector exits before making the harness. Off-board indicator wiring, remaining external connections and switch packaging require a separate pass. Check the physical camera and ToF alignment before calibrating the overlay. Their compact center spacing is 15.5 mm, while the current firmware starts at 18 mm.

After downloading, open [the local player](../../../renders/P4D-exploded-loop.html) beside its MP4 file for continuous playback.

## Check the downloaded kit

From this folder run `python check.py` and `python verify.py --projects-only` to check the eight STL files and the two saved P4D beds against the manifest. Run `python -m unittest test_print_kit` to exercise the missing-file checks. The full `python verify.py` also checks the local slice logs and G-code after regenerating the beds.

## Regeneration

From this folder using Blender 5.3, Python 3, PrusaSlicer and FFmpeg on PATH, run the following. The animation script uses NVIDIA OptiX when available and otherwise renders on the CPU. The existing P4C body project supplies the printer settings.

```text
blender -b --factory-startup --python-exit-code 1 -P connectors.py
blender -b ../P4C/P4C.blend --python-exit-code 1 -P design.py
blender -b P4D.blend --python-exit-code 1 -P trial.py
blender -b P4D.blend --python-exit-code 1 -P play.py
python check.py
python beds.py prusa-slicer-console
python verify.py
blender -b P4D.blend --python-exit-code 1 -P movie.py -- frames
python encode.py ffmpeg
```
