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
print('Verified FFC, four expander maps, eleven switches and fourteen LED circuits')
