"""Composite Blender frames. Requires Pillow, imageio-ffmpeg and Arial / Consolas."""
import sys, subprocess, os
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'build/media'))
import imageio_ffmpeg
stages=[
 (0,'Power and chassis','Protected battery   /   Fuel gauge   /   USB-C charging'),
 (2.2,'Carrier and door boards','ESP32-S3   /   Key switches   /   I²C expanders'),
 (4.05,'Displays and sensors','Twin displays   /   Hall switch   /   Speaker   /   Flexible cable'),
 (6.05,'Fascia and flip shield','Magnetic catches   /   Retained keycaps   /   Indicator windows'),
 (7.6,'Twin hinge pins','Two short pins leave the center clear for the flexible cable.'),
 (10.6,'Magnetic closure','Two pairs hold the shield closed. The Hall switch requests sleep.'),
 (14,'Flip to wake','The opening chirp plays as the magnet leaves the Hall switch.'),
 (16.3,'Open detent','Magnetic detents hold the panel against the printed stops.')]
def font(name,size):
    return ImageFont.truetype(os.environ.get(name,name+'.ttf'),size)
mono=font('consolab',19)
title=font('arialbd',35)
caption=font('arial',22)
bg=Image.new('RGB',(1280,800),'#0b111b')
d=ImageDraw.Draw(bg)
for r in range(820,0,-4):
    k=(1-r/820)**2
    d.ellipse((640-r,400-r*.67,640+r,400+r*.67),fill=(11+int(46*k),17+int(55*k),27+int(64*k)))
accent='#ffb35c'
d.text((54,33),'SURVEY  /  07     +     TRICORDER',font=mono,fill=accent)
d.text((1226,33),'MECHANICAL ASSEMBLY    /    REV G',anchor='ra',font=mono,fill='#a1b4c7')
d.line((54,69,1226,69),fill='#425360',width=1)
d.line((54,759,1226,759),fill='#43505d',width=4)
cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x800','-r','12','-i','-', '-i',str(root/'main/boot.wav'),'-af','volume=0.55,adelay=14400:all=1,apad','-t','18','-c:a','aac','-c:v','libx264','-threads','4','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(root/'renders/assembly.mp4')]
proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for i in range(216):
    n=max(j for j,row in enumerate(stages) if row[0]<=i/12)
    _,heading,note=stages[n]
    layer=Image.open(root/f'build/frames/{i:04}.png').convert('RGBA')
    frame=bg.copy()
    shadow=layer.getchannel('A').filter(ImageFilter.GaussianBlur(14)).point(lambda v:v//2)
    frame.paste((0,0,0),(128,101,1152,677),shadow)
    frame.paste(layer,(128,82),layer)
    draw=ImageDraw.Draw(frame)
    draw.text((54,664),f'{n+1:02}',fill=accent,font=title)
    draw.text((124,664),heading,fill='#fff7e9',font=title)
    draw.text((124,713),note,fill='#c4d5e3',font=caption)
    draw.line((54,759,54+1172*(i+1)/216,759),fill=accent,width=4)
    proc.stdin.write(frame.tobytes())
proc.stdin.close()
assert proc.wait()==0
