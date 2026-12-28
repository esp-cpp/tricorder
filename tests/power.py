"""Run with KiCad Python and pass the exported P4 kicadxml netlist."""
import csv
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

import pcbnew

base = Path(__file__).resolve().parents[1] / 'electrical'
board = pcbnew.LoadBoard(str(base/'Tricorder.kicad_pcb'))
pads = {f.GetReference(): {int(p.GetNumber()): p.GetNetname().lstrip('/')
         for p in f.Pads() if p.GetNumber()} for f in board.GetFootprints()}
for ref, signals in {
    'J1': 'GND V33 SDA SCL',
    'J5': 'DC RST CS GND V33 CLK MOSI',
    'J7': 'CELL GND', 'J8': 'CELL BAT', 'J9': 'BAT GND',
    'J11': 'LID_OPEN GND',
}.items():
    assert pads[ref] == dict(enumerate(signals.split(), 1)), ref
assert [pads['U1'][i] for i in range(1,14)] == (
    'DC RST LID_OPEN CS SDA SCL DIN WS CLK BCLK MOSI V33 GND'.split())
# From the Waveshare 4.3-inch schematic J3 and Rev I carrier, physical pins.
expected = {'V33': (2,12), 'GND': (5,13), 'SDA': (12,5), 'SCL': (14,6), 'LID_OPEN': (11,3)}
with (base/'power/p4-harness.csv').open() as f:
    rows = list(csv.DictReader(f))
    assert len(rows) == 5
    assert {r['net']: (int(r['P4_J3_pin']), int(r['empty_U1_pad'])) for r in rows} == expected
nets = ET.parse(sys.argv[1]).findall('./nets/net')
assert len(nets) == 5
for net in nets:
    name = net.get('name').lstrip('/')
    host, dest = expected.pop(name)
    assert {(n.get('ref'), int(n.get('pin'))) for n in net.findall('node')} == {
        ('J3', host), ('U1', dest)}
    assert pads['U1'][dest] == name
assert not expected
print('Verified Rev M power/display copper, CSV and all five P4 harness nets')
