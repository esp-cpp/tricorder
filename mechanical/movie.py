"""Composite Blender frames. Requires Pillow, imageio-ffmpeg and Arial / Consolas."""
import sys, subprocess, os, math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'build/media'))
import imageio_ffmpeg
stages=[
 (0,'Power and chassis','Protected battery   /   Fuel gauge   /   USB-C charging'),
 (2.2,'Carrier and door boards','ESP32-S3   /   Key switches   /   I²C expanders'),
 (5.3,'XIAO ESP32-S3 Sense','The expansion board mates to the XIAO between the USB port and the display.'),
 (7.65,'Camera and flex cable','The flex runs from the Sense socket to the camera above USB-C. Check tail reach before fitting the plate.'),
 (10.4,'5.8 GHz motion radar','The antenna faces through the plain plastic wall. The printed seat sets the air gap.'),
 (12.8,'8 × 8 depth sensor','The VL53L5CX looks parallel to the camera through a separate aperture.'),
 (14.55,'Recessed optics','The camera pocket locates the lens behind the gasket, inside the original outline.'),
 (18.05,'Displays and sensors','Twin displays   /   Hall switch   /   Speaker   /   Flexible cable'),
 (20.05,'Fascia and flip shield','Magnetic catches   /   Retained keycaps   /   Indicator windows'),
 (21.6,'Twin hinge pins','Two short pins leave the center clear for the flexible cable.'),
 (24.6,'Magnetic closure','Two pairs hold the shield closed. The Hall switch requests sleep.'),
 (28,'Flip to wake','The opening chirp plays as the magnet leaves the Hall switch.'),
 (30.3,'Open detent','Magnetic detents hold the panel against the printed stops.')]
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
d.text((1226,33),'MECHANICAL ASSEMBLY    /    REV K',anchor='ra',font=mono,fill='#a1b4c7')
d.line((54,69,1226,69),fill='#425360',width=1)
d.line((54,759,1226,759),fill='#43505d',width=4)
frames=root/'build/frames-depth'
assert all((frames/f'{i:04}.png').is_file() for i in range(384)), 'Render the complete assembly sequence first'
sequence=[(f'{i:04}',i/12) for i in range(384)]
sequence[292:292]=[('flush',24.29)]*36
service=[('keepers',16.55)]*36+[('harness',16.55)]*60
for sensor in range(3):
    steps=[(f'swap{sensor}-{i:02}',16.55) for i in range(42)]
    service+=steps+[steps[-1]]*12+steps[::-1]
sequence[199:199]=service
sequence[175:175]=[('0174',14.51)]*36
sequence[119:119]=[(f'flex{i:02}',9.91) for i in range(36)]
assert all((frames/(name+'.png')).is_file() for name,_ in sequence if name not in ('flush','keepers','harness'))
cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x800','-r','12','-i','-', '-i',str(root/'main/boot.wav'),'-af','volume=0.55,adelay=69400:all=1,apad','-t',str(len(sequence)/12),'-c:a','aac','-c:v','libx264','-threads','4','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(root/'build/assembly-new.mp4')]
proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for i,(name,time) in enumerate(sequence):
    n=max(j for j,row in enumerate(stages) if row[0]<=time)
    _,heading,note=stages[n]
    if name in ('keepers','harness'):
        layer=Image.open(root/f'renders/{name}.png').convert('RGBA').resize((1024,576),Image.Resampling.LANCZOS)
    elif name=='flush':
        heading='Finished sensor end'
        note='The recessed depth sensor and lens share the USB edge. The radar sits behind the unbroken wall.'
        layer=Image.new('RGBA',(1024,576))
        layer.paste(Image.open(root/'renders/flush.png').resize((818,576),Image.Resampling.LANCZOS),(103,0))
    else:
        layer=Image.open(frames/(name+'.png')).convert('RGBA')
    frame=bg.copy()
    shadow=layer.getchannel('A').filter(ImageFilter.GaussianBlur(14)).point(lambda v:v//2)
    frame.paste((0,0,0),(128,101,1152,677),shadow)
    frame.paste(layer,(128,82),layer)
    draw=ImageDraw.Draw(frame)
    def point_label(label,x,y,end,top):
        draw.line([(x,y),(end,top)],fill=accent,width=3)
        draw.ellipse((x-5,y-5,x+5,y+5),fill=accent)
        w=draw.textlength(label,font=mono)/2+14
        draw.rounded_rectangle((end-w,top-18,end+w,top+18),radius=5,fill='#101e2c',outline=accent)
        draw.text((end,top),label,font=mono,fill='#fff7e9',anchor='mm')
    if name=='keepers':
        heading='Three removable plates'
        note='Each plate uses two recessed M1.6 × 4 screws. Install the brass inserts in the empty fascia first.'
        point_label('RADAR',215,366,239,182)
        point_label('CAMERA',695,335,597,205)
        point_label('TOF',978,408,1050,527)
    if name.startswith('swap'):
        module=['Radar','Camera','8 × 8 depth sensor'][int(name[4])]
        phase=int(name[-2:])//13
        returning=(i-367)%96>=54
        heading=module+'   /   '+('Refit' if returning else 'Removal')
        if phase==3:
            heading=module+'   /   Empty seat'
            note='The brass inserts stay in the fascia. The other two sensor plates stay fastened.'
        elif returning:
            note=['Start both screws by hand. Seat the heads gently and check for movement.',
                  'Align the plate with the bosses. Keep leads and flex clear of the edges.',
                  'Slide the replacement into its pocket. Check alignment and cable clearance.'][phase]
        else:
            note=['On the detached fascia, back out both screws with a slim slotted driver.',
                  'Lift the plate straight off the two bosses.',
                  'Withdraw the sensor toward the rear. Disconnected cables are omitted for clarity.'][phase]
    if name=='harness':
        heading='Before sensor removal'
        note='Disconnect power. Lift the fascia, unplug J12 and J13, release the camera flex and clear the speaker.'
        point_label('J12 RADAR',410,593,244,517)
        point_label('J13 TOF',459,452,668,585)
        point_label('CAMERA FLEX',669,245,515,149)
    if name.startswith('flex'):
        # Project assembly datums with the orthographic orbit in camera_detail.py.
        angle=math.radians(43+83*int(name[4:])/35)
        a,b=math.sin(angle),math.cos(angle)
        for label,x,y,z,tx,ty in [('XIAO ESP32-S3',6,46,3.9,225,610),
                                  ('SENSE BOARD',6,46,9.5,191,368),
                                  ('FPC SOCKET',4,55.5,11.25,250,150)]:
            if label == "FPC SOCKET" and int(name[4:])>15:continue
            x,y,z=x-4,y-54,z-15
            u=640+16*(b*x+a*y)
            v=370-16*(z-.39*(a*x-b*y))/math.hypot(1,.39)
            point_label(label,u,v,tx,ty)
        heading='Sense camera stack'
        note='Gold marks the flex route. Confirm the actual cable length, lateral offset and bend radius on the bench.'
    if name=='flush':
        point_label('8x8 TOF',531,425,267,533)
        point_label('CAMERA',647,401,684,621)
        point_label('RADAR',810,353,1096,229)
    if time==14.51:
        heading='Forward sensor alignment'
        note='All three face the USB edge. Keep metal out of the radar window and both optical paths clear.'
        for label,x,y,end,top in [('8x8 TOF',334,324,235,162),('CAMERA',491,320,539,135),
                                 ('5.8 GHz RADAR',808,399,934,195),('CAMERA FLEX',523,439,369,581)]:
            point_label(label,x,y,end,top)

    draw.text((54,664),f'{n+1:02}',fill=accent,font=title)
    draw.text((124,664),heading,fill='#fff7e9',font=title)
    draw.text((124,713),note,fill='#c4d5e3',font=caption)
    draw.line((54,759,54+1172*(i+1)/len(sequence),759),fill=accent,width=4)
    if i==211:frame.save(root/'renders/sensor-stack.png')
    if i==271:frame.save(root/'renders/keeper-guide.png')
    if i==307:frame.save(root/'renders/wiring-guide.png')
    proc.stdin.write(frame.tobytes())
proc.stdin.close()
assert proc.wait()==0
(root/'build/assembly-new.mp4').replace(root/'renders/assembly.mp4')
