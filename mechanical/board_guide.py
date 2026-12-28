"""Generate the S3 assembly maps from board_pads.csv (reportlab + pymupdf)."""
from pathlib import Path
import csv
from collections import defaultdict
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import A4,landscape
import pymupdf

base=Path(__file__).parent
with (base/'board_pads.csv').open() as f:
    pads=list(csv.DictReader(f))
pdf=base/'Board guide.pdf'
c=Canvas(str(pdf),pagesize=landscape(A4),invariant=1)
c.setTitle('Survey 07  /  S3 board guide and fit templates')
s=landscape(A4)[0]/1000
H=landscape(A4)[1]/s
navy='#132E46'
teal='#007269'
blue='#245B9E'
amber='#A8491D'
violet='#694789'
ink='#395267'
white='#FFFFFF'
pale='#EFF4F6'

def rect(x,y,w,h,col,r=6):
    c.setFillColor(HexColor(col))
    c.roundRect(x,H-y-h,w,h,r,fill=1,stroke=0)
def text(x,y,t,size=13,color=navy,bold=False,center=False,width=990):
    font='Helvetica-Bold' if bold else 'Helvetica'
    length=stringWidth(t,font,size)
    assert length<=width and x+length/(2 if center else 1)<999,t
    c.setFillColor(HexColor(color))
    c.setFont(font,size)
    (c.drawCentredString if center else c.drawString)(x,H-y,t)
def line(points,color=ink,lw=1.5):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(lw)
    c.lines([(x,H-y,u,H-v) for (x,y),(u,v) in zip(points,points[1:])])
def dot(x,y,r,col):
    c.setFillColor(HexColor(col))
    c.circle(x,H-y,r,stroke=0,fill=1)
def header(n,title,sub):
    c.scale(s,s)
    rect(0,0,1000,H,pale if n!=4 else white,0)
    text(30,29,'SURVEY  07     /     XIAO ESP32-S3 SENSE                                     PROTOTYPE GUIDE      +      0'+str(n),12,teal,True)
    text(30,68,title,29,navy,True)
    text(30,92,sub,14,ink)
def foot(t):
    line([(30,655),(970,655)],'#B7C9D2',1)
    text(30,678,t,13,ink,True)
    c.showPage()
def card(x,y,w,title,lines,col=teal):
    rect(x,y,w,42+18*len(lines),white)
    rect(x,y,5,42+18*len(lines),col,2)
    text(x+14,y+22,title,15,col,True,width=w-20)
    for i,t in enumerate(lines):
        text(x+14,y+42+i*18,t,12.8,navy,width=w-20)

header(1,'What goes inside the S3 tricorder','Two custom PCBs carry the switches and logic. The small modules connect to the main carrier unless shown otherwise.')
rect(344,120,312,382,navy,12)
text(500,147,'01   /   MAIN CARRIER     REV M',16,white,True,True)
text(500,168,'60.96 x 114.30 mm    /    fixed body',13,'#CAE0E8',False,True)
rect(362,187,276,74,'#214861')
text(500,210,'U1    XIAO ESP32-S3',16,white,True,True)
text(500,230,'Firmware, USB-C, Wi-Fi and charger',13,white,False,True)
text(500,248,'Sense expansion adds camera socket',13,white,False,True)
for i,(t,d) in enumerate([('U2 + U3    /    PCF8574','3 keys, 12 LEDs and amplifier enable'),('U6    /    PCF8574','Reads radar motion on port P0'),('Power + signal distribution','3V3, ground, SPI, I2C and I2S'),('J10    /    hinge connection','4 conductors through the center gap')]):
    text(369,287+i*56,t,14,'#7FE2D0',True)
    text(369,306+i*56,d,13,white)
for side,groups in enumerate([
    [('Power     /     J6 to J9',['1S pack via MAX17048 gauge board','J6 reads charge. J7 feeds the switch','at J8. J9 goes to XIAO BAT pads.'],amber),
     ('Camera     /     Sense socket',['Camera head on its own flex','Parallel image data and control','Aim along the USB edge.'],blue),
     ('Displays     /     J5 + J11, J1',['ST7789 main TFT via SPI at J5','J11 controls its backlight enable.','SSD1306 I2C status OLED at J1'],blue),
     ('Sound     /     U4 + LS1',['MAX98357A amplifier board via I2S','U4 outputs return to LS1 pads,','then to the speaker pair.'],violet)],
    [('Environment     /     J2, J3, J4',['SHT31 temperature and humidity','BH1750 ambient light','ICM-20948 9-axis IMU'],teal),
     ('Radar     /     J12',['AT581X module behind end wall','I2C control plus OUT to R18 and U6','Five-wire removable lead'],teal),
     ('Depth     /     J13',['VL53L5CX on Pololu 3417','8 x 8 ranges over I2C','Four-wire removable lead'],teal),
     ('Lid     /     U5',['DRV5032FA on three leads','Magnet on door triggers sleep.','Output to GPIO3 and J11'],amber)]]):
    for i,(t,ls,col) in enumerate(groups):
        y=116+100*i
        card(29 if not side else 692,y,279,t,ls,col)
        x,u=(308,344) if not side else (656,692)
        line([(x,y+46),(u,y+46)],col,2.5)
        dot(x,y+46,3,col)
        dot(u,y+46,3,col)
for x in [488,496,504,512]:line([(x,502),(x,544)],amber,2)
text(528,527,'J10 to door J1    /    GND   SDA   SCL   3V3',13,amber,True)
rect(129,544,742,90,navy)
text(500,570,'02   /   DOOR PCB     REV L     +     76.2 x 63.5 mm',16,white,True,True)
text(500,594,'Two PCF8574 expanders read 11 physical buttons and drive the ALARM and IDENT LEDs.',14,white,False,True)
text(500,615,'The door has no processor or display. Both screens stay in the main body.',13,'#B3D4DB',False,True)
foot('Blue = image and display    /    Green = sensing    /    Orange = power and lid    /    Purple = audio     +     Lines group related connections.')

def pcb(name,x,y,k,labels=True):
    w,h=(60.96,114.3) if name=='Main' else (76.2,63.5)
    groups=defaultdict(list)
    rect(x,y,w*k,h*k,navy,0)
    rect(x+1,y+1,w*k-2,h*k-2,'#155753' if labels else white,0)
    for row in pads:
        if row['board']!=name:continue
        a=x+float(row['right_mm'])*k
        b=y+float(row['down_mm'])*k
        r=float(row['drill_mm'])*k/2
        ref=row['ref']
        groups[ref].append((a,b))
        if not r:
            pw,ph=float(row['width_mm'])*k,float(row['height_mm'])*k
            col='#FFAB59' if row['pad']=='1' else ('#B4D6D2' if labels else ink)
            rect(a-pw/2,b-ph/2,pw,ph,col,0)
            continue
        if labels:
            if row['pad']=='1':rect(a-k,b-k,2*k,2*k,'#FFAB59',0)
            else:dot(a,b,r+1.1,'#B4D6D2')
            dot(a,b,r,navy if ref!='Mount' else white)
        else:
            dot(a,b,r,navy)
            dot(a,b,r-.42,white)
            if row['pad']=='1':rect(a-r-1,b-r-1,1.5,1.5,amber,0)
    if not labels:return
    def tag(ref,a,b,sz=10):
        text(x+a*k,y+b*k,ref,sz,white,True,True)
    if name=='Main':
        for ref,a,b in [('J7',6.35,5.6),('J8',6.35,12),('J9',11.43,12),('U5',15,26.3),('U4  8 / 9',54.6,3),('LS1',54.6,13.4),
                  ('J11',16.5,34),('J5',30.48,24.8),('U4  1 - 7',49.53,28.6),('J13',9,32),('J12',8.5,61.5),('J10',30.48,107.4),
                  ('U1',30.48,10),('U2',13.97,53.34),('U6',30.48,53.34),('U3',45.72,53.34),('D1 - D12',30.5,85.6)]:
            tag(ref,a,b)
        for i,ref in enumerate(['J1','J2','J3','J4','J6']):tag(ref,43.18 if i==3 else 7.62+11.43*i,46.3 if i==3 else 39 if i in (1,2) else 41.7)
        for i,ref in enumerate(['MODE','HOLD','RF']):tag(ref,10.16+20.32*i,94.8)
    else:
        for ref,a,b in [('J1',38.1,8),('U1',21.6,32.6),('U2',54.6,32.6),('D1',51,20),('D2',41.85,55.4)]:
            tag(ref,a,b)
        for i,t in enumerate('ACPT POOL INTRSHP TRICRDR EMRG FWD INPUT RVS ERASE I E'.split()):
            pts=groups['SW'+str(i+1)]
            a,b=[(sum(axis)/4-origin)/k for axis,origin in zip(zip(*pts),(x,y))]
            tag(t,a,b+.65,8 if len(t)>4 else 9)

header(2,'Find the solder pads','Component side, instrument open. An orange pad marks pin 1. The dots follow the saved KiCad copper layouts.')
pcb('Main',46,129,4.42)
pcb('Door',372,127,4.3)
text(47,120,'MAIN    /    USB EDGE UP',12,teal,True)
text(372,118,'DOOR    /    HINGE EDGE UP',12,teal,True)
card(718,127,253,'Soldered leads',['J1 OLED     J2 humidity','J3 light','J5 TFT        J6 gauge','J11 backlight     U5 Hall','D1-D12 main LED pads','D1-D2 door LEDs'],blue)
card(718,290,253,'Removable leads',['J12 radar, pin 1 toward USB','J13 depth, pin 1 at left','J4 IMU, entry at right'])
card(371,420,599,'Main J10 to door J1    /    four solder tabs at each end',['1 GND      2 SDA      3 SCL      4 3V3     /     2.54 mm pitch, straight through','Allow 44.4 mm of flexible span between board faces. Keep the rigid ends outside','the bend. Match pad numbers before attaching the second board.'],amber)
card(371,530,599,'The two groups marked U4 go to one amplifier',['Pads 1-7 feed the module. Pads 8-9 bring its outputs back beside LS1. Route the','speaker pair together. Never ground either output. U5 is a remote Hall switch.','U1 on the door is an expander, distinct from the XIAO on the main board.'],violet)
foot('Placement guide only    /    See board_pads.csv for every pin, net and drill coordinate. Use sheet 04 for a full-size template.')

header(3,'Pack the wiring in layers','Use scrap cord and paper ribbon first. The paths below are routing proposals. The IMU loop, head looms and hinge flex are modeled in Blender.')
card(30,121,453,'01   /   Under the main carrier',['Fit the dummy battery and gauge. Bring J7 and J9 up by the','USB end. Run J8 to the right slider along the wall. Route J6','to the gauge below. Keep wires off the cell and screw posts.','Connect the XIAO underside BAT leads before seating U1.'],amber)
card(30,250,453,'02   /   Across the hinge',['Feed the flex through both mouths before securing the boards.','Keep its 10.2 mm wide center lane free of the three main key','stems and the HOLD lamp leads. Secure the straight ends.','Fit hinge pins, then fold slowly and check both end stops.'],amber)
card(30,379,453,'03   /   Crown and camera',['J12 exits left and rises along the left wall. J13 exits toward','USB and crosses behind the lens, above the audio board.','Attach the camera flex at the Sense socket. Verify real tail','length and latch access with the audio tray in position.'])
card(30,508,453,'04   /   Controls and indicators',['Dress the three Hall leads toward the right side. Split LED','leads into small groups at the windows. Keep clear of all','plungers and magnets. Route door D2 to the angled ID face','through its lead channel. Leave slack for opening the fascia.'])
card(517,121,453,'05   /   Front screens and sensors',['Bring J5 and J11 to the TFT, and J1 to the angled OLED.','J2 and J3 go to the upper vents and light port. Bolt','the IMU bridge over U2 and U6. Connect J4 to the','right QT port with a short four-way JST-SH cable.'],blue)
card(517,250,453,'06   /   Audio and closure',['Wire U4 before seating the tray. Keep the LS1 pair away','from the antenna and I2C leads. Rehearse unplugging the','head and lifting the speaker cassette. Check the shell sits','flush under finger pressure before installing screws.'],violet)
card(517,379,453,'Clearance watch    /    3.75 mm nominal',['The main PCF bodies end at Z 4.25. The TFT starts at Z 8.0.','Their footprints overlap. Allow for solder, insulation and','mounting strips before committing to any crossing here.','Move bulky headers and cable loops outside this overlap.'],amber)
card(517,508,453,'Match signals, not cable colors',['J1-J4, J6, J13     GND / 3V3 / SDA / SCL','J12 adds OUT as pin 5. J10 uses a different order.','J5     DC / RST / CS / GND / 3V3 / CLK / MOSI','J11     EN / GND     |     U5     VCC / GND / OUT'],blue)
foot('No live battery in the mock-up. Mark each wire only after a complete open, close and service cycle. Add slack before trimming.')

header(4,'Paper fit templates   /   actual size','Print on A4 landscape at 100% with scaling disabled. Measure the reference line before using these outlines.')
k=mm/s
pcb('Main',55,145,k,False)
pcb('Door',330,145,k,False)
text(55,131,'MAIN   /   60.96 x 114.30 mm',12,navy,True)
text(330,131,'DOOR   /   76.20 x 63.50 mm',12,navy,True)
def pattern(x,y,w,h,t):
    rect(x,y,w*k,h*k,navy,0)
    rect(x+.65,y+.65,w*k-1.3,h*k-1.3,white,0)
    text(x,y-8,t,11,navy,True)
pattern(330,412,44.4,10.2,'Free hinge span   /   44.4 x 10.2')
pattern(330,491,34,34,'TFT   /   34 x 34')
pattern(474,491,28,18,'OLED   /   28 x 18')
pattern(635,145,36,60,'Pack   /   36 x 60')
pattern(801,145,25.7,20.3,'Gauge   /   25.7 x 20.3')
pattern(801,341,25.4,17.78,'IMU   /   25.4 x 17.78')
for x in (2.54,22.86):
    for y in (2.54,15.24):
        dot(801+x*k,341+y*k,1.25*k,navy)
        dot(801+x*k,341+y*k,1.25*k-.6,white)
pattern(801,255,19.4,17.8,'Amp   /   19.4 x 17.8')
line([(643,419),(643+50*k,419)],navy,1)
for i in range(6):
    a=643+10*i*k
    line([(a,412),(a,425)],navy,1)
text(643,404,'50 mm reference',13,navy,True)
for i,t in enumerate(['Top edge faces USB on the main PCB','and the hinge on the door PCB.','Circles are drills. Solid blocks are SMD.','Paper shows footprints only. Use the','3D gauges for heights and key alignment.']):
    text(643,474+21*i,t,13,ink)
foot('Mechanical mock-ups only    /    Do not fabricate copper from this drawing. The ribbon template excludes the solder tabs.')
c.save()
doc=pymupdf.open(pdf)
for i,name in enumerate(['board-guide','board-layout']):
    doc[i].get_pixmap(matrix=pymupdf.Matrix(2,2)).save(base/(name+'.png'))
