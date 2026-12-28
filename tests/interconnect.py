"""Run with KiCad Python. Verify the generated copper against the firmware pin map."""
from pathlib import Path
import pcbnew as pcb

base = Path(__file__).resolve().parents[1] / "electrical"
def load(folder):
    board = pcb.LoadBoard(str(folder / "Tricorder.kicad_pcb"))
    return {f.GetReference(): {int(p.GetNumber()): p.GetNetname().lstrip("/")
            for p in f.Pads() if p.GetNumber()} for f in board.GetFootprints()}

main, door = load(base), load(base / "Door")
assert main['J10'] == door['J1'] == {1:'GND', 2:'SDA', 3:'SCL', 4:'V33'}
def ports(board, ref, address):
    chip = board[ref]
    for i in range(3):
        assert chip[1+i] == ('V33' if address & (1<<i) else 'GND')
    assert [chip[j] for j in (8,14,15,16)] == ['GND','SCL','SDA','V33']
    return [chip[j] for j in (4,5,6,7,9,10,11,12)]

keys = ports(door,'U1',0x24) + ports(door,'U2',0x25)
assert keys[:11] == 'ACPT POOL INTRSHP TRICRDR EMRG FWD INPUT RVS ERASE I E'.split()
for i, signal in enumerate(keys[:11],1):
    assert door[f'SW{i}'] == {1:signal,2:signal,3:'GND',4:'GND'}
leds = ports(main,'U2',0x20) + ports(main,'U3',0x21)
assert leds[:12] == 'ALPHA BETA GAMMA DELTA PAGE FREEZE RADIO PWR LOW GOOD PULSE USB'.split()
assert keys[11:13] == ['ALARM','IDENT']
for board, outputs in [(main,leds[:12]),(door,keys[11:13])]:
    for i, signal in enumerate(outputs,1):
        assert board[f'R{i+3}'] == {1:'V33',2:f'AN{i}'}
        assert board[f'D{i}'] == {1:f'AN{i}',2:signal}
assert ports(main,'U6',0x22)[0] == 'MOTION'
assert main['J13'] == dict(enumerate('GND V33 SDA SCL'.split(),1))
assert main['J12'] == dict(enumerate('GND V33 SDA SCL RAD_OUT'.split(),1))
assert main['R18'] == {1:'RAD_OUT',2:'MOTION'}
for ref in ('C8','C9'):
    assert main[ref] == {1:'V33',2:'GND'}
print('Verified FFC, five expander maps, eleven switches and fourteen LED circuits')

# PCB origins relative to the open Blender assembly. Compare centers, in mm.
def check_centers(folder, origin, cable, cable_xy, switches):
    board = pcb.LoadBoard(str(folder / 'Tricorder.kicad_pcb'))
    targets = {f'SW{i}': point for i, point in enumerate(switches, 1)}
    targets[cable] = cable_xy
    for f in board.GetFootprints():
        name = f.GetReference()
        if name not in targets:
            continue
        x, y = targets.pop(name)
        pads = [pad.GetPosition() for pad in f.Pads()]
        assert len(pads) == 4
        cx = origin[0] + sum(pcb.ToMM(p.x) for p in pads)/4 - 100
        cy = origin[1] - sum(pcb.ToMM(p.y) for p in pads)/4 + 70
        assert abs(cx-x) < .01 and abs(cy-y) < .01, (name, cx, cy)
    assert not targets

check_centers(base, (-30.48,63.5), 'J10', (0,-45.72),
              [(-20.32,-35.56),(0,-35.56),(20.32,-35.56)])
check_centers(base / 'Door', (-38.1,-70), 'J1', (0,-73.81),
              [(-27,-81),(-27,-91),(-10,-81),(-10,-91),(22,-85),
               (-26,-113),(-26,-124),(-9,-113),(-9,-124),(9,-118),(26,-118)])
print('Verified switch centers and flex endpoints against mechanical datums')
# U4 remote MAX98357A harness, LS1 bridge output, SD, gain, input remap.
assert main['U4']==dict(enumerate('V33 GND GAIN AMP_EN DIN WS BCLK SP_P SP_N'.split(),1))
assert main['LS1']=={1:'SP_P',2:'SP_N'}
assert [main['U1'][j] for j in (7,8,10)]==['DIN','WS','BCLK']
assert leds[12:]==['MODE','HOLD','RF','AMP_EN']
for i, key in enumerate(leds[12:15],1):
    assert main[f'SW{i}']=={1:key,2:key,3:'GND',4:'GND'}
for ref, net in [('R3','GAIN'),('R16','AMP_EN'),('C5','GND'),('C6','GND')]:
    assert main[ref]=={1:'V33',2:net}
for ref, pads in main.items():
    if ref not in ('U4','LS1'):
        assert not {'SP_P','SP_N'}.intersection(pads.values())
print('Verified MAX98357A interface, isolated speaker nets and main keys')

# U5 is always powered. Only a logic-level backlight enable shares the wake line.
assert main['U5'] == {1:'V33', 2:'GND', 3:'LID_OPEN'}
assert main['J11'] == {1:'LID_OPEN', 2:'GND'}
assert main['R17'] == {1:'V33', 2:'LID_OPEN'}
assert main['C7'] == {1:'V33', 2:'GND'}
assert {(ref, pin) for ref, pads in main.items() for pin, net in pads.items()
        if net == 'LID_OPEN'} == {('U1',3), ('U5',3), ('J11',1), ('R17',2)}
print('Verified DRV5032, D2 wake line and backlight enable')
