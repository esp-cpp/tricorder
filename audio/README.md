# Rev I audio

[Listen to the 4.5-second demo](preview.wav) · [Firmware](../main/sound.hpp) · [Printable cradle](../mechanical/print/Audio%20cradle.stl)

The sound set uses original synthesized effects. Short rising chirps mark button presses, a paired tone confirms a capture, and a fluttering sweep follows a completed Wi-Fi survey. EMRG adds a one-shot warning to the flashing lamps. The preview is the digital source. The small driver, grille and enclosure will change its timbre.

## Simulated transport

Run `python audio/transport.py` from the repository root to rebuild `main/transport.wav` from the project's original effects. The firmware and QEMU console share the four-second, 24 kHz mono PCM cue. Enable **SOUND** in the console to hear it when you tap **ACPT** at pattern lock.

## Controls

Press ACPT first and keep holding it while tapping a second key. ACPT itself acknowledges an alert and exits review immediately.

| Second key | Result |
|---|---|
| TRICRDR | Play the embedded demo or replacement WAV |
| FWD / RVS | Raise or lower volume by 10 points. Levels are 0, 10, 20 and 30%. Zero shuts down U4 |
| POOL | Toggle automatic scan sounds while keeping key and alert feedback |

Opening the shield plays boot.wav once unless muted. Folding it interrupts playback and disables the amplifier. Light sleep preserves audio settings. Power-up restores 20% volume and enables scan sounds. Key feedback can interrupt playback. Scan cues skip a busy player. Muting also silences EMRG. Its lamps remain active.

## Assembly

![Exploded view of the breakout, cradle and speaker](../renders/audio.png)

**Use the Rev L or Rev I main carrier with this firmware.** MODE, HOLD and RF ground U3 P4, P5 and P6 respectively. On Rev D those switches would ground active I²S outputs. The door and its four-wire flex are unchanged.

U4 is a wiring harness for the [Adafruit 3006 MAX98357A](https://www.adafruit.com/product/3006). Solder short insulated leads directly to the module without headers or a screw terminal. Match labels using the [breakout pin guide](https://learn.adafruit.com/adafruit-max98357-i2s-class-d-mono-amp/pinouts). The carrier has seven logic and power pads plus two separate output pads.

| U4 pad | Module | Carrier |
|---|---|---|
| 1 | VIN | Regulated 3.3 V |
| 2 | GND | Common ground |
| 3 | GAIN | R3, 100 kΩ to 3.3 V for +3 dB |
| 4 | SD | U3 at 0x21 P7, R16 10 kΩ to 3.3 V for left channel when enabled |
| 5 | DIN | XIAO D6 GPIO43 |
| 6 | LRC | D7 GPIO44 |
| 7 | BCLK | D9 GPIO8 |
| 8 | OUT+ | LS1 pad 1 |
| 9 | OUT− | LS1 pad 2 |

Fit C5 (47 µF) and C6 (100 nF) across the supply, pad 1 positive. LS1 is a [CDS-15118B-L100](https://media.digikey.com/pdf/Data%20Sheets/CUI%20Inc%20All%20Brands%20PDFs/CDS-15118B-L100.pdf), 15 × 11 × 3 mm, 8 Ω, 0.7 W rated. Keep the speaker leads together as a short twisted pair. Both outputs are driven. **Never ground either lead or attach a common-ground headphone jack.**

1. Print the Rev I cradle flat base down. The amplifier tray moves inward to clear the camera. Dry-fit the bare breakout on approximately 0.5 mm insulating tape in the tray. Check solder clearance underneath and the height of actual components against the sensor head.
2. Thread the speaker wires through the side slot and seat the driver with the diaphragm facing the right grille. Seal the slot around the leads. Keep adhesive away from the diaphragm.
3. Align the chamber at Y 48, Z 21.8 mm using the [assembly datum](../ASSEMBLY.md). Use a peelable, replaceable perimeter gasket to attach the rim to the fascia, nominally 0.3 mm compressed. Leave a free pull tab on the rear edge. The cassette must lift out for [sensor access](../SENSORS.md#sensor-retention). Replace the gasket after service and check retention before closing. Keep the grille and sensor vents open. Leave enough wire slack to lift the fascia.
4. With power disconnected, check polarity and isolation from ground. Test on USB with the battery disconnected first. Check startup, mute, demo, all keys and LED operation. Listen for rattles, clipping and startup pops.
5. With the displays on and Wi-Fi scanning, monitor 3.3 V, peak current and regulator temperature during playback on USB and battery separately. Check the speaker differential voltage and temperature with the loudest clip. Use a differential probe across the speaker. The software cap alone cannot guarantee safe speaker power. Check sensor readings for thermal drift before closing the case.

## Custom playback

Replace [main/playback.wav](../main/playback.wav) with a short uncompressed 24 kHz mono signed 16-bit little-endian PCM WAV, then rebuild and flash. Allow 48 kB per second plus the header within the 6 MiB app partition. Check the final image size. All seven clips must parse or audio startup logs “Audio unavailable”.

The [renderer](render.py) uses Python's standard library. Run `python audio/render.py` from the repository root to regenerate the six effects and preview. Copy the preview to main/playback.wav to restore the demo. The [PCM reader](../main/wave.hpp) feeds both stereo slots identically to [espp::Audio](https://esp-cpp.github.io/espp/audio/audio_example.html) from a separate task.

## Local effects pack

See [recording rights and the draft CBS request](LICENSING.md) before distributing a project with third-party sounds.

The default build embeds the original effects. To use another set without changing tracked WAV files, point the ESP-IDF build at an absolute directory containing one or more replacement files. Missing files fall back to the defaults. Use 24 kHz mono 16-bit PCM. Only use material you have permission to use and check redistribution permissions before sharing a firmware image.

[import_effects.py](import_effects.py) converts local MP3 effects with FFmpeg, levels peaks to about −6 dBFS and writes a listening preview plus six WAVs under the ignored `build/effects` directory. It uses the filenames listed in the [TrekCore effects index](https://www.trekcore.com/audio/). No downloaded effects are included in this repository.

| Source | Local WAV | Trigger |
|---|---|---|
| tng_tricorder_open.mp3 | boot.wav | Open shield |
| tng_tricorder6.mp3 | save.wav | INPUT |
| tng_tricorder5.mp3 | back.wav | ERASE, RVS or RF off |
| tng_tricorder9.mp3 | alarm.wav | EMRG on |
| tng_tricorder8.mp3 | scan.wav | Completed Wi-Fi scan when enabled and idle |
| tng_tricorder2.mp3 | playback.wav | ACPT + TRICRDR |

From an activated ESP-IDF PowerShell in the project root, with FFmpeg on PATH and the six MP3s in `build/trekcore`, run

~~~powershell
python audio/import_effects.py build/trekcore
idf.py -B build/device -D "TRICORDER_AUDIO_DIR=$PWD/build/effects" build
~~~

Listen to `build/effects/preview.wav` in table order. The short original tick remains in use. To restore all default effects in this build directory, run `idf.py -B build/device -D "TRICORDER_AUDIO_DIR=" build`. The override persists in that directory's CMake cache until cleared.
