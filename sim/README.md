# Live tricorder console

[Open the running simulator](http://127.0.0.1:8077/) · [Offline captures](../renders/screens.html)

The interactive target runs on Espressif's ESP32-S3 QEMU machine. The browser sends each key to the guest UART. The guest uses the same [display code](../main/interface.hpp) and [record bank logic](../main/door.hpp) as the handheld. ESPP writes two rectangles to one virtual 400 × 240 RGB565 panel. QMP captures that panel after every action. The browser extracts the TFT at (0,0), 240 × 240, and OLED at (256,88), 128 × 64. The OLED colors represent lit and unlit pixels.

## Run

Initialize the pinned ESPP sources from the repository root with `git submodule update --init --depth 1 vendor/espp`.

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

## Sensor views

![Presence history and OLED](../renders/radar.png)
![Camera test pattern and OLED](../renders/camera.png)

MODE and TRICRDR cycle through field, spectrum, presence, camera, depth, overlay, IMU and 3D attitude. D, C, V, Y, J and Q jump to the sensor views. Press period twice or enable AUTO for radar warm-up. Toggle G to see motion history. In camera view, HOLD freezes the moving target while the OLED continues to show radar status. Toggle O or U to inject a disconnected module and again to recover. These shortcuts and the synthetic test pattern exist only in the simulator.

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

This target injects debounced actions and synthetic samples. Lid blanking, indicators, volume and playback status are simulated. It does not emulate the physical switch buses, sleep current, radio scans, audio output, optical capture or radar hardware. A separate test guest checks all fourteen actions, ACPT combinations, retained state and framebuffer changes without touching your current session.

## Offline regression captures

From the repository root, with Clang and Python with Pillow installed, run the following. Use build/ui.exe on Windows.

~~~sh
mkdir -p build
clang++ -std=c++20 -Wall -Werror tests/ui.cpp -o build/ui
python sim/snapshots.py build/ui
~~~

Open renders/screens.html locally. The buttons and arrow keys switch between five fixed captures. Assertions check the 240 row and eight page transfers, bounds, header colors, OLED content, recall and distinct frames.
