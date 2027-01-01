# Live tricorder console

[Play in your browser](https://esp-cpp.github.io/tricorder/) · [Connect to local QEMU](http://127.0.0.1:8077/) · [Offline captures](../renders/screens.html)

The local guest runs on Espressif's ESP32-S3 QEMU machine. The browser sends each key to the guest UART. The guest uses the same [display code](../main/interface.hpp) and [record bank logic](../main/door.hpp) as the handheld. ESPP writes the OLED and the changed TFT band to a shared virtual 400 × 240 RGB565 panel. QMP captures that panel after every action. The browser extracts the TFT at (0,0), 240 × 240, and OLED at (256,88), 128 × 64. The OLED colors represent lit and unlit pixels.

## Run

Install the pinned ESP-IDF Component Manager with `python -m pip install -r requirements.txt` from the repository root in your ESP-IDF environment. The guest build resolves the [shared graphics manifest](../components/tricorder_graphics/idf_component.yml) and [guest lockfile](dependencies.lock).

In the configured Windows checkout run the following from the repository root. Use one server at a time. If the local page is already online, just open it.

~~~powershell
.\sim\start.ps1 -Test
.\sim\start.ps1
~~~

Use -Build after source changes. The local toolchain lives under the ignored root build directory. Cleaning that entire directory will remove the local IDF installation. On a new machine use an ESP-IDF v6.1 environment and install Espressif's qemu-xtensa tool, then refresh your IDF shell. Both the [ESPP guide](https://esp-cpp.github.io/espp/qemu.html) and [IDF graphics instructions](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-guides/tools/qemu.html) describe the virtual panel.

~~~sh
python "$IDF_PATH/tools/idf_tools.py" install qemu-xtensa
. "$IDF_PATH/export.sh"
cd sim
idf.py set-target esp32s3
idf.py build
python run.py --test
python run.py
~~~

Open http://127.0.0.1:8077/ on the same machine. Stop a foreground run with Ctrl+C. The server is loopback-only. All tabs share one guest, so use one active controller. A new process starts with empty banks. The launcher uses SDL's dummy video backend to service display transfers without a second window. QMP uses private pipes and the serial link uses a temporary local port. The IDF simulator image is for QEMU only. Never flash it onto the instrument.

## Away team

![Four animated Holodeck scans from WebAssembly](captures/lcars.gif)

To recreate the clip from a local WebAssembly build on a little-endian host, run
the following from the repository root.

~~~sh
node sim/web/capture.mjs
ffmpeg -f rawvideo -pix_fmt rgb565le -s 480x480 -framerate 10 -i sim/build/lcars.rgb565 -vf 'split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse=dither=none' -loop 0 sim/captures/lcars.gif
~~~

Use **1–4** to start a scan. **L** switches between Science and Holodeck. **Shift+N** sends the equivalent ACPT + INPUT chord. From a legacy page the chord opens Life Signs. The original eight instrument views stay available. Their readings are independent of the Holodeck setting.

| Key | View | SCI on the handheld | SIM in Holodeck |
| --- | --- | --- | --- |
| 1 | Life Signs | Radar motion event and independent minimum ToF range | A badge resolves during the sweep |
| 2 | Geology | Relative relief from 64 ToF zones, with missing cells omitted | A moving dilithium seam |
| 3 | Subspace | Strongest Wi-Fi RSSI from each survey | Two phase traces converge and drift apart |
| 4 | Transport | Live camera, projected depth, tracking brackets and gyro stability | Three animated gates converge on pattern lock |

![Science and Holodeck frames captured from QEMU](../renders/away-team.png)

The radar has no bearing or identity information. A range can belong to a different object. Science reports surface relief, signal strength and stability only. All QEMU sensor inputs are synthetic, including those marked SCI.

- **AUTO** advances simulated time. Turn it off to step with period. **SOUND** opts into browser previews of the project effects. The guest decides acquisition and scan sound enablement. The browser plays the clips without emulating an amplifier.
- Try **1**, then **G** after warm-up. Toggle **O** for radar loss. **B** cycles depth data, no returns and sensor loss. **U** toggles camera availability. **W** switches the radio.
- In **4** the synthesized target periodically settles. The Science counter needs a camera frame, a central registered return, low angular rate and eight fresh stable range comparisons. A missing sensor, movement or a jump over 35 mm resets it. The thresholds are provisional until bench testing.
- **H** freezes both displays. **N** records the displayed scan into the selected eight-entry RAM bank. **P** recalls, **R/F** browse and **A** returns to live operation. A recalled scan retains its original SCI or SIM label and phase. The camera record is a 24 × 18 four-level thumbnail. No full camera frame goes into a bank.
- On the instrument use **MODE** or **TRICRDR** to cycle from Attitude to the four scans. Hold **ACPT** and tap **INPUT** to toggle the interpretation. Plain INPUT still saves. ACPT + POOL mutes or restores scan effects.

### Simulated transport

Enable **SOUND**, select **4** (Transport) and wait for **PATTERN LOCK** in Science or Holodeck. Tap **A** or click **ENERGIZE** to start. On the handheld, tap **ACPT**. The action fires on release so using a button combination won't start a transport. **H** (HOLD) can preserve a live lock. Recalling a saved lock cannot initiate transport.

The [four-second sequence](../renders/transport.mp4) shows the simulated beam on the main screen and buffer progress on the lower display. Acquisition restarts after completion. Close the lid or leave Transport to cancel. The cue follows scan effects and volume settings.

### Science transporter

Press **4** with Holodeck off. The canister moves across the simulated bench and then rests in the center. **SOUND** enables the lock chirp. The guest generates the canister and the depth grid from one scene.

During a Science transport, keep the camera steady. The depth samples at lock define a fixed region. The handheld continues capturing JPEG frames and fills the swept region by interpolating between the two visible sides of each live row. This approximation works best with a small object against a plain background. A moving object can escape the effect. After completion the normal live view returns.

The QEMU scene has known geometry, so the sweep removes the cylinder and its shadow to expose the animated bench. The local webcam preview uses the same simulated silhouette and blends pixels from either side. Center the subject inside the brackets. Holodeck uses the standalone transporter animation.

![Acquiring a moving canister](../renders/transport-tracking.png)
![Pattern lock](../renders/transport-lock.png)

On the handheld the camera feeds RGB565 pixels directly to the display between the header and footer. The renderer projects each valid ToF zone through the same optics as the camera overlay. Lavender points show distant returns, gold marks the near surface and mint marks lock. The brackets follow the connected region around the closest visible return. The meter advances only on fresh depth samples. A centered stable target triggers a short expanding ring. This is a geometric range check, without object recognition.

**USE WEBCAM** optionally replaces the simulated background in this browser tab. Allow video if prompted. The overlay still follows the simulated canister, so it will not track objects in your webcam image. No webcam pixels are sent to QEMU or the server. HOLD freezes the preview. INPUT records the guest thumbnail, never the webcam. Changing views, hiding the tab or choosing STOP WEBCAM stops the local stream.

## Browser hosting

[GitHub Pages](https://esp-cpp.github.io/tricorder/) runs the C++ [simulator](main/simulator.hpp) in WebAssembly. Each tab has its own instrument and volatile record banks. Reload to reset. Both builds use the same input handling, simulated sensors, ESPP render3d scenes, firmware drawing code, and console. The [browser adapter](web/adapter.mjs) reads both RGB565 buffers directly from WebAssembly memory. Use QEMU to exercise the ESP32-S3 guest and serial path.

To build locally, activate Emscripten 4.0.23 and use a Python virtual environment, Git and Node 22 or later from the repo root. Component Manager reuses the guest’s managed packages if present. Otherwise it restores only the seven graphics and support packages into `sim/build/web-components`. The build verifies their contents against both lockfiles. No ESP-IDF toolchain or QEMU installation is required for the browser.

~~~sh
python3 -m pip install -r requirements.txt
python3 sim/web/build.py --test
node sim/web/check.mjs
python3 -m http.server 8081 --bind 127.0.0.1 --directory sim/build/pages
~~~

Open http://127.0.0.1:8081/. The [Pages workflow](../.github/workflows/pages.yml) tests and deploys this folder when simulator or firmware sources change on main. Only the five bundled sound cues are copied. The optional webcam stays local.

After building, run `node sim/web/benchmark.mjs` to time all four scans in
Science and Holodeck modes. It warms up each scene for 100 steps and measures
500 more. Median and 95th percentile times include the simulator, rendering
and the JavaScript adapter. The last column counts TFT pixels in changed
eight-row spans. Browser presentation, LCD transfers and startup are excluded.
Use the same computer and Node version when comparing builds.

## Sensor views

![Presence history and OLED](../renders/radar.png)
![Camera test pattern and OLED](../renders/camera.png)

MODE and TRICRDR cycle through field, spectrum, presence, camera, depth, overlay, IMU, 3D attitude, Life Signs, Geology, Subspace and Transport. D, C, V, Y, J and Q jump to the sensor views. Press period twice or enable AUTO for radar warm-up. Toggle G to see motion history. In camera view, HOLD freezes the moving target while the OLED continues to show radar status. Toggle O or U to inject a disconnected module and again to recover. These shortcuts and the synthetic test pattern exist only in the simulator.

![3D depth map and OLED](../renders/depth.png)

Press **V**, then enable AUTO. The same ESPP renderer as the hardware draws a moving foreground object, a sloping wall and a missing zone. H freezes the map. B cycles through normal data, an empty scene and a missing module. The depth ranges are synthetic.

### Nine-axis test

![Synthetic IMU readings](../renders/imu.png)

Press **J** and enable AUTO. Check all three XYZ rows change, press **H** to freeze them and **H** again to resume. The simulator exercises the display with synthetic samples. The physical I²C driver and magnetic interference need bench testing.

### 3D orientation

![Magnetic heading, 3D case and vectors](../renders/attitude.png)

Select **Q** or press MODE after the numeric IMU page. Turn on AUTO. The white pointer on the case aims toward the scanner nose. The red index is magnetic north. Cyan shows acceleration and orange shows the angular rate vector. The OLED reports both magnitudes. **H** freezes and releases the display. **B** steps through simulated magnetic interference, a missing module and normal operation. Return to the normal state before checking depth, which shares the fault selector.

![QEMU with a disturbed magnetic field](../renders/disturbed.png)

### Test camera registration

![Independent simulated camera and range returns](../renders/overlay.png)

Press **Y** and enable **AUTO**. A 100 mm square moves 250 mm in front of the camera against a wall 1.8 m away. The camera and ToF sample different rays. Red centers should stay on the gold square. Cyan centers indicate distant returns. The correction for the sideways baseline is about 17 pixels on the square and 2 pixels on the wall. Marks can cross a silhouette because the two sensors see slightly different surfaces.

**H** holds both sources. Press **B** twice to check the empty scene and missing ToF. The camera stays visible. Press B again to restore depth. **U** removes or restores the camera. **Z** checks sleep and resume. The synthetic camera uses its own known geometry so device calibration changes do not affect this test.

## Try it

1. Turn on AUTO or press period to advance test readings. HOLD freezes environmental data. RF continues to update until toggled off.
2. Press INPUT, advance a sample and press INPUT again. POOL shows the last record. RVS moves back, FWD moves forward, ERASE removes the displayed record. ACPT exits recall.
3. Switch to bank E. Trigger EMRG and acknowledge with ACPT. INTRSHP toggles CSV. Close and reopen the lid to check blanking and state retention.
4. Press Shift with F, R, P or T to simulate the ACPT chords. You can also hold A while pressing another key.

| Input | Keys |
|---|---|
| MODE, HOLD, RF | M, H, W |
| ACPT, POOL, INTRSHP, TRICRDR, EMRG | A, P, S, T, X |
| FWD, INPUT, RVS, ERASE, banks I / E | F, N, R, K, I / E |
| Presence, camera, depth, overlay, IMU, attitude | D, C, V, Y, J, Q |
| Cycle ToF data, empty scene, disconnected | B |
| Motion, radar connected, camera connected | G, O, U |
| Lid, sample | Z, period |

This target injects debounced actions and synthetic samples. Lid blanking, indicators, volume and playback status are simulated. It does not emulate the physical switch buses, sleep current, radio scans, I²S audio output, optical capture or radar hardware. A separate test guest checks all fourteen actions, ACPT combinations, retained state and framebuffer changes without touching your current session.

## Shared display pipeline

| QEMU Field and status OLED | QEMU accelerometer, gyro and magnetometer |
|---|---|
| ![Field](captures/field.png) | ![IMU](captures/imu.png) |
| **3D attitude and heading** | **Depth surface and color map** |
| ![Attitude](captures/attitude.png) | ![Depth](captures/depth.png) |
| **Science pattern lock** | **Simulated transport over the camera** |
| ![Lock](captures/sci-transport.png) | ![Transport](captures/dematerialize.png) |

All three targets use [ScanDisplay](../main/scan_display.hpp) and [DepthView](../main/depth.hpp).
The [page table](../main/navigation.hpp) configures an `espp::lcars::Display` for the
240 × 240 TFT. Physical keys advance through all twelve pages. The four survey
pages use the component's title, curved page column, mode badge and status band. The plot is 208 × 172
pixels. Camera samples and projected depth marks share a 12-pixel shift to
the right so that the optical axis stays in the center of the plot.
Only a live transporter lock enables ACPT. The door controller checks the
mode, alert state and lock again before starting a simulated transport.
The four animated scans use the render2d Raster, widgets and instruments on a
28.1 KiB indexed layer and one 480-byte RGB565 row. The [page configuration](../main/navigation.hpp)
sets the LCARS frame to Antonio Bold at 16 pixels. Plot labels and the status
OLED share the same one-bit glyphs. The rail numbers use the small espp bitmap.
All three builds include [the same glyph tables](../main/antonio.hpp).

The [Antonio sources](../fonts/antonio) include Bold and Regular under the
[SIL Open Font License](../fonts/antonio/OFL.txt). The tables are checked in.
Only regeneration requires Pillow (tested with 13.0.0 and FreeType 2.14.3).
Run `python tools/make_antonio.py` at the repository root, or pass `--check`
to verify them. The generator maps the micro sign to Antonio's Greek mu for µT.
Ship the license with copies of the simulator or firmware.

[Readout](../main/typography.hpp) blends the proportional fonts into one TFT row
at a time. Temperature, signal strength and illuminance use 48-pixel digits with
24-pixel units when they fit. Other readings use the largest fitting 32, 24 or
16-pixel face, with a compact bitmap fallback. The °C, °/s and µT symbols are
for display only. Record storage and CSV units are unchanged.

The 128 × 64 door OLED uses four 16-pixel lines. Longer lines switch to a compact 6 × 8
bitmap doubled vertically. Two trailing dots mark text beyond 21 columns.

Camera samples and transporter effects are composed before comparison, including
frames where all text stays the same. The depth and attitude pages combine
render3d with an 8 × 8 color map or a heading indicator. Invalid returns are black.
The short red compass ray points toward magnetic north when the estimate is valid.

[Transfers](../main/transfers.hpp) receives complete TFT rows in increasing order.
One 3,840-byte buffer holds eight native RGB565 rows. DirtyRegions compacts
changed rectangles in place and swaps just the outgoing pixels for the SPI panel.
The simulator consumes the native pixels directly. Both sinks finish reading each
region before the next strip arrives. The TFT driver programs both axes for each rectangle. It invalidates
the history on wake. The physical OLED retains its independent SSD1306 page cache.

The simulator updates a persistent native-endian framebuffer. QEMU combines changes
into one vertical band because its virtual panel waits for each transfer. The
WebAssembly adapter exposes a half-open X range per eight-row strip to the canvas.
Closing clears the framebuffers and invalidates the comparison history.

With emsdk active, the build command above runs [the replay test](../tests/graphics.cpp)
before building the site. It compares every reconstructed TFT pixel against the full
renderer output, checks unchanged frames and invalidation, and varies the camera
behind a fixed overlay. The test reports mean pixel coverage and SPI window counts
for 100 animated frames per Holodeck page. These are traffic estimates. Use hardware
to measure actual frame time, bus overhead and RAM headroom.

## Portable tests

After a firmware, guest or browser build, run the following from the repository
root with a C++20 compiler. CMake reuses the graphics packages restored by
Component Manager. Use a fresh test directory after switching package sources.

~~~sh
cmake -S tests -B build/host -DCMAKE_BUILD_TYPE=Release
cmake --build build/host --config Release
ctest --test-dir build/host -C Release --output-on-failure
~~~

The [display test](../tests/display.cpp) checks glyph coverage, unit symbols, OLED packing and overflow,
camera bracket geometry, magnetic north and every depth cell. The [replay
test](../tests/graphics.cpp) independently swaps the full reference frame and
compares it pixel by pixel with the SPI rectangles. The other targets cover
audio, sensor conversion, controls, power transitions and pattern lock.

To test a local espp checkout, configure another directory with
`-DRENDER2D_DIR=/absolute/path/to/espp/components/render2d`. Neither firmware
lockfile changes. When `render2d_canvas.hpp` is available, the suite also draws
the [RGB565 overlays](../main/display.hpp) with RendererCanvas and checks
unchanged strips. The normal instrument uses Raster for the four-bit particle
layer and for direct drawing on 3D strips. A moving camera can change the final
pixels even if every overlay stays still.

## Offline regression captures

With Pillow installed, use the UI test executable to regenerate the viewer.
For a multi-configuration generator, use the executable under Release.

~~~sh
python sim/snapshots.py build/host/ui_test
~~~

Open renders/screens.html locally. The buttons and arrow keys switch between five fixed captures. Assertions check the 240 row and eight page transfers, bounds, header colors, OLED content, recall and distinct frames.
