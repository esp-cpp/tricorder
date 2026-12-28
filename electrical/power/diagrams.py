"""Run with reportlab and PyMuPDF. Coordinates are measured from the top."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth
from harness import rows
from budget import estimate
import pymupdf

root = Path(__file__).parent
W,H=1000,700
doc=Canvas(str(root/'wiring.pdf'),pagesize=(W,H),invariant=1)
doc.setTitle('Survey 07  /  Power and interconnects')
navy='#10283E'
aqua='#00776C'
blue='#245DA4'
orange='#B64B19'
muted='#445B70'
white='#FFFFFF'

def rect(x,y,w,h,color,r=8):
    doc.setFillColor(HexColor(color))
    doc.roundRect(x,H-y-h,w,h,r,fill=1,stroke=0)
def label(x,y,s,size=14,color=navy,font='Helvetica',width=940):
    assert stringWidth(s,font,size)<=min(width,W-x),s
    doc.setFillColor(HexColor(color))
    doc.setFont(font,size)
    doc.drawString(x,H-y,s)
def bold(x,y,s,size=14,color=navy,width=940):
    label(x,y,s,size,color,'Helvetica-Bold',width)
def start(n,title,subtitle):
    rect(0,0,W,H,'#F5F8FB',0)
    bold(36,34,'SURVEY  /  07     +     TRICORDER                                        ELECTRICAL    /    '+n,12,aqua)
    bold(36,78,title,31)
    label(36,104,subtitle,15,muted)
def card(x,y,w,title,lines,color=aqua):
    rect(x,y,w,50+len(lines)*20,white)
    rect(x,y,5,50+len(lines)*20,color,2)
    bold(x+16,y+25,title,16,color,w-23)
    for i,line in enumerate(lines):
        label(x+16,y+48+20*i,line,13,navy,width=w-23)
def wire(x1,x2,y,color=aqua):
    doc.setStrokeColor(HexColor(color))
    doc.setLineWidth(2)
    doc.line(x1,H-y,x2,H-y)
    for x in [x1,x2]:
        doc.setFillColor(HexColor(color))
        doc.circle(x,H-y,3,stroke=0,fill=1)
def footer(s):
    rect(34,628,932,48,'#FCEADF')
    bold(49,657,s,14,orange,905)
    doc.showPage()
def pair(y,title,lines,other,details,net,color=aqua):
    card(36,y,350,title,lines,color)
    card(614,y,350,other,details,color)
    wire(386,614,y+53,color)
    bold(405,y+41,net,13,color,200)

start('01   /   EXISTING','XIAO ESP32-S3 Sense  /  displays and camera',
      'Three independent signal paths. Connector pin numbers refer to the Rev I carrier. Match names on the display modules.')
pair(132,'U1   /   Sense expansion board',['Camera socket on the Sense board','DVP data + clock + sync + SCCB'],
     'OV camera   /   forward view',['Use the supplied camera connector.','No connection to J1 or J5.'],'Camera flex',blue)
pair(235,'U1   /   SPI2 + display control',['D0 / D1 / D3     GPIO1 / 2 / 4','D8 / D10           GPIO7 / 9'],
     'J5   /   ST7789 main TFT',['1 DC   2 RST   3 CS   4 GND   5 3V3','6 CLK   7 MOSI     |     write only'],'SPI and control')
pair(338,'U1   /   shared I2C at 100 kHz',['D4    GPIO5    SDA','D5    GPIO6    SCL'],
     'J1   /   SSD1306 status OLED',['1 GND   2 3V3   3 SDA   4 SCL','128 x 64   /   address 0x3C'],'Two-wire bus')
pair(441,'U5   /   Hall switch output',['LID_OPEN also goes to D2 / GPIO3.','High when the instrument is open.'],
     'J11   /   TFT backlight control',['1 EN   2 GND    |    logic only','Use a buffered active-high enable.'],'Backlight enable',orange)
label(38,562,'I2S audio uses D6 / GPIO43 (DIN), D7 / GPIO44 (WS) and D9 / GPIO8 (BCLK). All modules share ground.',14)
label(38,589,'The camera uses GPIO10-18, 38-40, 47 and 48. Its control bus runs on the second I2C controller.',14)
footer('Leave microSD empty. GPIO7, 8 and 9 are reused for display and audio. Hold SD CS / GPIO21 high.')

start('02   /   EXISTING','Rev I carrier  /  battery and distribution',
      'Trace the battery path in order. J8 interrupts the positive lead. USB-C powers the XIAO directly and feeds its charger.')
pair(132,'Protected 1S pack   /   JST PH',['Match polarity on both JST sockets.','Gauge remains attached when off.'],
     'MAX17048   /   inline gauge',['Second JST to J7   1 CELL   2 GND','Logic J6   1 GND   2 3V3   3 SDA   4 SCL'],'Pack + return',orange)
pair(235,'J7 to J8   /   master switch',['J7.1 to J8.1 via carrier CELL trace','SPST between J8.1 and J8.2'],
     'J9 to U1   /   underside pads',['J9.1 to BAT+   /   J9.2 to BAT-','J7.2 and J9.2 share ground.'],'J8.2 to J9.1',orange)
pair(338,'USB-C   /   XIAO port',['Native USB data and power','Charging requires J8 closed.'],
     'U1   /   onboard charger and rail',['BAT pads connect to the charger.','U1.14 (5V) unused on this carrier.'],'USB input',blue)
pair(441,'U1.12   /   regulated 3V3',['Common return at U1.13','Check rail headroom before full load.'],
     'V33   /   carrier loads',['Displays, sensors, LEDs, U4 and door','Measure at J5.5, J13.2 and U4.1.'],'Single supply')
label(38,560,'J10 to door J1     1 GND     2 SDA     3 SCL     4 3V3       /       Straight-through solder-tab flex',15)
label(38,590,'J12 radar     1 GND   2 3V3   3 SDA   4 SCL   5 OUT          J13 ToF     1 GND   2 3V3   3 SDA   4 SCL',14)
footer('Disconnect both USB and battery before rewiring. Never connect the P4 harness with the XIAO installed.')

start('03   /   PROPOSED','P4 + C6  /  touch and camera prototype',
      'Waveshare ESP32-P4-WIFI6-Touch-LCD-4.3 only. The five-wire harness on sheet 04 replaces the XIAO on the bench.')
pair(132,'USB TO UART   /   USB-C',['Use one power input for first tests.','Leave USB OTG and battery empty.'],
     'Onboard source selection',['USB and battery boost feed VCC_5V.','Power switch feeds Core_5V.'],'5 V input',orange)
pair(235,'J2   /   optional protected 1S',['1 BAT+    2 GND    MX1.25','Check actual polarity and ratings first.'],
     'Battery power and charging',['U19 ETA6098 charges the cell.','U17 boosts BAT to Boost_5V.'],'Battery branch',orange)
pair(338,'Core_5V   /   U2 regulator',['ESP_3V3 feeds the onboard logic.','J3.2 supplies the carrier after checks.'],
     'P4   /   onboard resources',['C6 radio via SDIO, onboard audio','Use the board speaker port only.'],'ESP_3V3')
pair(441,'J1   /   OV5647 camera kit',['15 contacts, 0.5 mm pitch, two lanes','Use the matching CSI cable.'],
     'P4   /   image and display pipeline',['CSI capture > overlay > DSI scanout','P2 factory touch LCD   480 x 800'],'MIPI CSI',blue)
label(38,562,'Camera control, touch and codec share GPIO7 / GPIO8. Keep the external sensor bus on GPIO3 / GPIO4.',14)
label(38,590,'J3.1 and J3.3 are unswitched relative to Core_5V. Leave both open. The RTC header is separate from J2.',14)
footer('Bench design only. Use USB first. The 2 Ah pack has insufficient margin in the stress scenario on sheet 05.')

start('04   /   PROPOSED','Bench harness  /  five connections',
      'Remove U1. Leave J5, J6, J7-J9, J11, U4 and LS1 disconnected. Use the existing carrier for the OLED, sensors and door.')
rect(36,139,330,316,navy)
rect(634,139,330,316,navy)
bold(56,174,'Waveshare J3   /   40-pin',19,white)
bold(654,174,'Rev I U1   /   empty pads',19,white)
colors=[orange,navy,blue,'#906B00',aqua]
for i,((net,pin,func,pad,dest,wire_color),ink) in enumerate(zip(rows,colors)):
    y=212+52*i
    bold(56,y+5,f'{pin:02}       {func}',17,white)
    bold(654,y+5,f'{pad:02}       {dest}',17,white)
    wire(366,634,y,ink)
    bold(389,y-9,net+'     /     '+wire_color,13,ink)
card(36,477,451,'Keep the internal bus separate',['J3 pins 4 and 6 share camera, audio and touch control.','J3 pins 12 and 14 are the new 100 kHz bus.','Check installed pull-ups before fitting R1 and R2.'],blue)
card(513,477,451,'Wire by pin number',['These rows are grouped by function, not header orientation.','Verify continuity to the silkscreen and check for shorts.','P4 firmware must configure GPIO5 for the Hall signal.'])
footer('Single source only. No XIAO, carrier battery, external 3V3 injection or J3 5V connection. Common ground is required.')

start('05   /   DESIGN TARGETS','Power budget  /  bench decisions',
      'Planning allocations only. Replace them with measurements in loads.csv and run budget.py. Charge current is excluded.')
for x,t in zip([50,280,464,640,823],['Scenario','3V3 load','5V system','Cell current','Runtime']):
    bold(x,155,t,14,muted)
for i,(board,mode) in enumerate([('S3','active'),('S3','stress'),('P4','active'),('P4','stress')]):
    rail,five,cell,hours=estimate(board,mode)
    y=170+49*i
    rect(36,y,928,43,white if i!=3 else '#FCEADF')
    for x,t in zip([50,280,464,640,823],[board+'   /   '+mode,f'{rail:.3f} A',f'{five:.3f} A' if five else 'n/a',f'{cell:.3f} A',f'{hours:.2f} h' if mode=='active' else '-']):
        bold(x,y+28,t,16,navy if i!=3 else orange)
label(38,391,'S3 shows total 3V3 demand under a linear supply assumption. P4 shows only the added 3V3 load at J3.2.',14)
label(38,415,'P4 cell current uses 3.2 V and 85% boost efficiency. Runtime assumes 80% of a nominal 2 Ah, 3.7 V pack.',14)
card(36,446,451,'01   /   Establish the baseline',['Run on USB with no cell. Log 5V input and J3.2.','Add the carrier in stages, then stream video with','ToF, Wi-Fi and audio. Measure transient minima.'],blue)
card(513,446,451,'02   /   Qualify the pack separately',['Check J2 polarity, charger current and temperature.','Verify all path ratings and low-cell margin. Reduce','load or select a qualified pack before battery trials.'],orange)
footer('The cited cell is rated 2 A continuous. The 2.44 A stress case is a sizing warning, not a measured peak.')
doc.save()
pdf=pymupdf.open(root/'wiring.pdf')
for i,page in enumerate(pdf):
    page.get_pixmap(matrix=pymupdf.Matrix(1.5,1.5)).save(root/f'page-{i+1}.png')
