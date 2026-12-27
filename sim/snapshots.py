"""Generate an offline viewer from the exact RGB565 frame stream. Pillow required."""
import io, base64, subprocess, sys
from pathlib import Path
from PIL import Image
root=Path(__file__).resolve().parents[1]
raw=subprocess.check_output([sys.argv[1]])
assert len(raw)==400*240*2*5
frames=[]
for i in range(5):
    data=raw[i*192000:(i+1)*192000]
    im=Image.frombytes('RGB',(400,240),data,'raw','BGR;16')
    buf=io.BytesIO()
    im.save(buf,format="PNG")
    if i==0:im.save(root/'renders/screens.png')
    frames.append('data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode())
assert len(set(frames))==5
html='''<!doctype html><html lang="en"><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Survey 07 · Display tests</title>
<style>body{background:#0b111b;color:#eee;font:16px system-ui;margin:7vh auto;padding:0 4vw;max-width:900px}
header,p{color:#a3bccd;font:15px monospace;line-height:1.6}h1{font-size:34px}
img{width:100%;image-rendering:pixelated;display:block}button{cursor:pointer;font:600 16px system-ui;padding:12px 18px;margin:4px;border:0;border-radius:18px;background:#29384a;color:white}
button[aria-pressed=true]{background:#ffb35c;color:#0b111b}nav{margin:22px 0}</style>
<header>ESPP &nbsp; / &nbsp; TRICORDER &nbsp; / &nbsp; SURVEY 07</header>
<h1>Display tests</h1>
<img id="frame" alt="Main TFT and status OLED">
<nav></nav>
<p>240 × 240 TFT &nbsp; + &nbsp; 128 × 64 OLED<br>Host captures of the firmware renderer with simulated readings. Use the arrow keys to switch scenes.</p>
<script>const frames=FRAMES;let active=0;
function show(i){active=(i+5)%5;document.querySelector('img').src=frames[active];
document.querySelectorAll('button').forEach((b,j)=>b.setAttribute('aria-pressed',j===active))}
;['Field','Spectrum','Hold','Recall','Alert'].forEach((label,i)=>{let b=document.createElement('button');b.textContent=label;b.onclick=()=>show(i);document.querySelector('nav').append(b)})
onkeydown=e=>{if(e.key==='ArrowLeft')show(active-1);if(e.key==='ArrowRight')show(active+1)};show(0)</script></html>'''
(root/'renders/screens.html').write_text(html.replace('FRAMES',repr(frames)),encoding='utf8')
