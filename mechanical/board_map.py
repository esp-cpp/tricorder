"""Read the two saved PCB layouts with KiCad Python, component side up."""
import csv
from pathlib import Path
import pcbnew as pcb

root = Path(__file__).resolve().parents[1]
with (root/'mechanical'/'board_pads.csv').open('w',newline='') as out:
    writer=csv.writer(out,lineterminator='\n')
    writer.writerow('board ref pad net right_mm down_mm drill_mm width_mm height_mm'.split())
    for board,folder in [('Main','electrical'),('Door','electrical/Door')]:
        layout=pcb.LoadBoard(str(root/folder/'Tricorder.kicad_pcb'))
        for f in sorted(layout.GetFootprints(),key=lambda f:f.GetReference()):
            for pad in sorted(f.Pads(),key=lambda p:(int(p.GetNumber() or 0),p.GetPosition().x,p.GetPosition().y)):
                pos=pad.GetPosition()
                net=pad.GetNetname().lstrip('/')
                writer.writerow([board,f.GetReference() if pad.GetNumber() or not pad.GetDrillSize().x else 'Mount',
                    pad.GetNumber(),net if not net.startswith('unconnected-') else 'NC',
                    round(pcb.ToMM(pos.x)-100,4),round(pcb.ToMM(pos.y)-70,4),pcb.ToMM(pad.GetDrillSize().x),pcb.ToMM(pad.GetSize().x),pcb.ToMM(pad.GetSize().y)])
