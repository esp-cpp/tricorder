"""Planning scenarios only. Update loads.csv with instrumented values."""
from pathlib import Path
import csv

folder = Path(__file__).parent
with (folder/'loads.csv').open() as f:
    loads = list(csv.DictReader(f))
# Screening assumptions, not rated efficiencies or operating limits.
buck, boost = 0.90, 0.85
cell_v, low_v, capacity_ah, usable = 3.7, 3.2, 2.0, 0.8

def estimate(profile, mode):
    def amps(p):
        return sum(float(r[mode+'_mA']) for r in loads if r['profile']==p)/1000
    aux = amps('both')
    if profile=='P4':
        five = amps('P4') + aux*3.3/(5*buck)
        cell_w = five*5/boost
        return (aux, five, cell_w/low_v, capacity_ah*cell_v*usable/cell_w)
    # S3 linear supply approximation, valid only while in regulation.
    current = aux + amps('S3')
    return (current, None, current, capacity_ah*usable/current)

if __name__=='__main__':
    for board in ('S3','P4'):
        for mode in ('active','stress'):
            rail, five, cell, hours = estimate(board, mode)
            print(board, mode, f'3V3 {rail:.3f} A',
                  f'5V {five:.3f} A' if five else 'linear model',
                  f'cell {cell:.3f} A', f'{hours:.2f} h' if mode=='active' else '')
    print('P4 3V3 figure is incremental. S3 includes processor. No charging load included.')
