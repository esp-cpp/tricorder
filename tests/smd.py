"""Run with KiCad Python. Check Rev M population and battery-side lead clearance."""
from pathlib import Path

import pcbnew as pcb

root = Path(__file__).resolve().parents[1] / "electrical"
for folder, expected in [(root, 142), (root / "Door", 88)]:
    board = pcb.LoadBoard(str(folder / "Tricorder.kicad_pcb"))
    main = folder == root
    chips = {"U2", "U3", "U6"} if main else {"U1", "U2"}
    surface = 0
    mounts = set()
    over_cell = []
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        pads = sorted((p for p in fp.Pads() if p.GetNumber()), key=lambda p: int(p.GetNumber()))
        if main and ref == "U1":
            for p in fp.Pads():
                if p.GetAttribute()==pcb.PAD_ATTRIB_NPTH and p.GetDrillSize().x==pcb.FromMM(2.3):
                    mounts.add((round(pcb.ToMM(p.GetPosition().x)-100,2),
                                round(pcb.ToMM(p.GetPosition().y)-70,2)))
        if main and ref == "J4":
            assert fp.GetValue() == "SM04B-SRSS-TB"
            tabs=[p for p in fp.Pads() if not p.GetNumber()]
            assert len(tabs)==2 and all(p.IsOnLayer(pcb.F_Paste) for p in tabs)
            assert all(abs(pcb.ToMM(a.GetPosition().y-b.GetPosition().y)-1)<.001
                       for a,b in zip(pads,pads[1:]))
            assert [p.GetNetname().lstrip("/") for p in pads] == ["GND", "V33", "SDA", "SCL"]
        if ref in chips:
            assert fp.GetValue() == "PCF8574DW" and len(pads) == 16
            for i in range(7):
                delta = pads[i+1].GetPosition() - pads[i].GetPosition()
                assert abs(pcb.ToMM(delta.y if main else delta.x) - 1.27) < 0.001
        for pad in pads:
            if ref=='J4' or ref in chips or ref.startswith(("SW", "R", "C", "D")):
                assert pad.GetAttribute() == pcb.PAD_ATTRIB_SMD, ref
                assert pad.IsOnLayer(pcb.F_Cu) and not pad.IsOnLayer(pcb.B_Cu)
                assert pad.IsOnLayer(pcb.F_Paste) == (not ref.startswith("D")), ref
                surface += 1
            elif main and pad.GetDrillSize().x:
                # Project the copper land onto the nominal 36 x 60 mm pack.
                pos, size = pad.GetPosition(), pad.GetSize()
                if (abs(pcb.ToMM(pos.x) - 130.48) <= 18 + pcb.ToMM(size.x)/2 and
                        abs(pcb.ToMM(pos.y) - 152.5) <= 30 + pcb.ToMM(size.y)/2):
                    over_cell.append(ref)
    assert surface == expected, surface
    if main:
        assert mounts == {(13.97,40.64),(34.29,40.64)}, mounts
        assert over_cell == ["J10"] * 4, over_cell
    print(folder.name, surface, "surface pads verified")
