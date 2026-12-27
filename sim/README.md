# Display test bench

[Offline scene viewer](../renders/screens.html) · [Single-frame preview](../renders/screens.png)

Both the physical [panel driver](../main/panels.hpp) and the [test adapter](main/preview.hpp) use [the same C++ pixel renderer](../main/interface.hpp). The adapter converts big-endian RGB565 rows back to native order and decodes eight SSD1306 pages into a 400 × 240 composite. The TFT is on the left and the OLED is on the right. The five scenes use synthetic readings. Recall saves a sample, changes the live sample, then recovers the original through the actual bank code.

## Desktop

From the repository root, with Clang and Python with Pillow installed, run the following. Use build/ui.exe on Windows.

~~~sh
mkdir -p build
clang++ -std=c++20 -Wall -Werror tests/ui.cpp -o build/ui
python sim/snapshots.py build/ui
~~~

Open renders/screens.html locally. The buttons and arrow keys switch between five fixed captures. Assertions check the 240 row and eight page transfers, bounds, header colors, OLED content, recall and distinct frames.

## ESP32-S3 emulation

Use Espressif's QEMU fork and an active ESP-IDF v6.1 shell, following the [ESPP guide](https://esp-cpp.github.io/espp/qemu.html) and [IDF graphics instructions](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-guides/tools/qemu.html).

~~~sh
python "$IDF_PATH/tools/idf_tools.py" install qemu-xtensa
. "$IDF_PATH/export.sh"
cd sim
idf.py set-target esp32s3
idf.py build
idf.py qemu --graphics monitor
~~~

On Windows PowerShell the install command uses "$env:IDF_PATH/tools/idf_tools.py". Refresh the IDF environment using export.ps1. Use an active graphical session. The [ESPP sample](https://github.com/esp-cpp/espp/tree/v1.6.0/components/qemu/example) warns that a missing display backend can stall a flush. Keep graphics enabled.

Expect a repeating Field, Spectrum, Hold, Recall and Alert sequence with a 2.5 s pause after each completed frame. The serial marker SURVEY_UI should show index 0 through 4 followed by 240 and 8. The standalone target exercises the drawing code and simulated state only. Validate hardware buses, physical color order, Hall wake, RF and audio on the device. Do not flash the simulator image onto your instrument.
