"""Edit the project's original UI recordings into a four-second transporter cue."""
from pathlib import Path
import wave, array, sys, math
root=Path(__file__).resolve().parents[1]/"main"
rate=24000
mix=[0.]*(4*rate)

def read(name):
    with wave.open(str(root/(name+".wav"))) as w:
        assert w.getparams()[:3]==(1,2,rate)
        a=array.array('h',w.readframes(w.getnframes()))
        if sys.byteorder=='big':a.byteswap()
        return a

def layer(a,start,speed,gain):
    offset=round(start*rate)
    n=min(int((len(a)-1)/speed),len(mix)-offset)
    for i in range(n):
        j=int(i*speed)
        part=i*speed-j
        edge=min(1,i/144,(n-i)/300)
        mix[i+offset]+=gain*edge*(a[j]+part*(a[j+1]-a[j]))

boot,scan,save,back=map(read,['boot','scan','save','back'])
layer(boot,0,.74,.7)
# Crossfade staggered, resampled sweeps to spread the original flutter.
for i in range(11):
    layer(boot,.025+i*.104,.167+i*.009,.145)
for i in range(33):
    t=i/32
    layer(scan if i%3 else scan[::-1],.29+t*2.19,.48+.55*t,
          .073+.082*math.sin(t*math.pi))
for i in range(7):
    layer(back,2.67+i*.077,.22+i*.048,.22)
layer(save,3.5,.79,.54)
layer(save,3.64,.75,.19)
peak=max(map(abs,mix))
pcm=array.array('h',(round(25400*x/peak) for x in mix))
if sys.byteorder=='big':pcm.byteswap()
with wave.open(str(root/'transport.wav'),'wb') as w:
    w.setparams((1,2,rate,0,'NONE','not compressed'))
    w.writeframes(pcm.tobytes())
