"""Render original, nonmusical interface sounds. Python 3 standard library only."""
from math import exp, pi, sin, tanh
from pathlib import Path
import wave, array, sys
ROOT = Path(__file__).resolve().parent
RATE = 24000
TAU = 2*pi

def burst(out, start, duration, f0, f1, level, modulation=0, flutter=0):
    phase = 0
    for i in range(round(duration*RATE)):
        t = i/RATE
        u = t/duration
        # Tight FM sidebands and an exponential pitch slew give a glassy attack.
        hz = f1+(f0-f1)*exp(-4*u)+flutter*sin(TAU*37*t)
        phase += TAU*hz/RATE
        env = min(1,t/.0025,(duration-t)/.006)**2 * exp(-1.6*u)
        carrier = sin(phase+modulation*exp(-5*u)*sin(phase*1.42))
        out[round(start*RATE)+i] += level*env*(carrier + .12*sin(phase*1.997))

def write(path,samples):
    pcm=array.array('h',(round(27000*tanh(x)) for x in samples))
    if sys.byteorder=='big': pcm.byteswap()
    with wave.open(str(path),'wb') as f:
        f.setparams((1,2,RATE,0,'NONE','not compressed'))
        f.writeframes(pcm.tobytes())

def sound(length,*events):
    out=[0.] * round(length*RATE)
    for args in events: burst(out,*args)
    return out

def scan():
    out=sound(.64,(0,.53,1860,1420,.11,.38,115))
    for i,pitch in enumerate([2210,2740,2390,3010,2260,2650,2020]):
        t=.012+.074*i
        burst(out,t,.061,pitch*.74,pitch,.55,.65,32)
        burst(out,t+.024,.065,pitch*1.32,pitch*.87,.21,.24,13)
    return out

clips={
    'boot':sound(.38,(0,.095,1150,2350,.7,.6),(.083,.076,2810,2010,.61,.4),
                 (.145,.21,1850,3280,.53,.55,10),(.184,.16,1900,3263,.17)),
    'tick':sound(.068,(0,.054,3150,2080,.69,.55),(.017,.046,1450,1510,.32)),
    'save':sound(.20,(0,.085,1500,1960,.72,.4),(.067,.12,2220,3120,.65,.6)),
    'back':sound(.15,(0,.048,2910,2430,.54,.28),(.038,.108,2270,1300,.7,.4)),
    'alarm':sound(.43,(0,.16,2380,1090,.8,.66,80),(.19,.19,2430,1070,.8,.66,80)),
    'scan':scan()
}
if __name__=='__main__':
    for name,data in clips.items(): write(ROOT.parent/'main'/(name+'.wav'),data)
    preview=[]
    for name,gap in [('boot',.23),('tick',.15),('tick',.18),('scan',.12),('scan',.27),
                     ('save',.3),('back',.26),('alarm',.2),('tick',.18)]:
        preview+=clips[name]+[0.]*round(gap*RATE)
    write(ROOT/'preview.wav',preview)
