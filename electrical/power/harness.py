"""Generate a standalone KiCad wiring sheet, not a PCB. Python 3.10+."""
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL
import csv

root = Path(__file__).parent
rows = [
    ('V33', 2, 'ESP_3V3', 12, '3V3', 'red'),
    ('GND', 5, 'GND', 13, 'GND', 'black'),
    ('SDA', 12, 'GPIO3', 5, 'D4', 'blue'),
    ('SCL', 14, 'GPIO4', 6, 'D5', 'yellow'),
    ('LID_OPEN', 11, 'GPIO5', 3, 'D2', 'green'),
]

def uid(key):
    return str(uuid5(NAMESPACE_URL, 'tricorder/p4-probe/' + key))

def generate():
    with (root/'p4-harness.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['net','P4_J3_pin','P4_function','empty_U1_pad','Rev_I_function','wire'])
        writer.writerows(rows)
    lib, parts = [], []
    def note(y, s, height=2):
        parts.append(f'(text "{s}" (exclude_from_sim no)(at 30.48 {y} 0)(effects(font(size {height} {height}))(justify left bottom))(uuid {uid(s)}))')
    note(25.4,'SURVEY 07   /   P4 PROTOTYPE    +    FIVE-WIRE TEST HARNESS',3)
    note(35.56,'Waveshare ESP32-P4-WIFI6-Touch-LCD-4.3   to   Tricorder carrier Rev I    /    bench only')
    note(43.18,'Selected contacts only. Follow physical pin numbers, not the row order below.')
    for side,ref,x,title in [(1,'J3',63.5,'P4 expansion'),(-1,'U1',213.36,'EMPTY XIAO pads')]:
        def fields(cx,cy):
            return ''.join(f'(property "{k}" "{v}" (at {cx} {cy+dy} 0)(effects(font(size 1.8 1.8))))'
                           for k,v,dy in [('Reference',ref,-27.94),('Value',title,-22.86)])
        name='Survey:'+ref
        body=pins=''
        for i,row in enumerate(rows):
            pin,func=row[1:3] if side==1 else row[3:5]
            y=15.24-7.62*i
            body+=f'(pin passive line(at {side*25.4} {y:.2f} {180 if side==1 else 0})(length 7.62)(name "{func}"(effects(font(size 1.5 1.5))))(number "{pin}"(effects(font(size 1.27 1.27)))))'
            pins+=f'(pin "{pin}" (uuid {uid(ref+str(pin))}))'
        lib.append(f'(symbol "{name}" (pin_names(offset 1.27))(in_bom no)(on_board no){fields(0,0)}(symbol "{ref}_0_1"(rectangle(start -17.78 19.05)(end 17.78 -19.05)(stroke(width 0.254)(type default))(fill(type background))))(symbol "{ref}_1_1"{body}))')
        parts.append(f'(symbol(lib_id "{name}")(at {x} 91.44 0)(unit 1)(in_bom no)(on_board no)(uuid {uid(ref)}){fields(x,91.44)}{pins}(instances(project "P4-harness"(path "/{uid("root")}"(reference "{ref}")(unit 1)))))')
    for i,(net,*_) in enumerate(rows):
        y=76.2+i*7.62
        parts.append(f'(wire(pts(xy 88.9 {y:.2f})(xy 187.96 {y:.2f}))(stroke(width 0)(type default))(uuid {uid(net)}))')
        parts.append(f'(label "{net}"(at 88.9 {y:.2f} 0)(effects(font(size 1.5 1.5))(justify left bottom))(uuid {uid("label"+net)}))')
    symbols = '\n'.join(lib).replace('Survey:', '')
    (root/'Survey.kicad_sym').write_text('(kicad_symbol_lib(version 20231120)(generator "kicad_symbol_editor")\n'+symbols+')\n')
    note(127,'Remove XIAO and disconnect carrier battery wiring, TFT, backlight and external amplifier before mating.')
    note(134.62,'Use only the P4 board supply. Never join J3 pins 1 or 3 (5 V) to V33. Verify J3 pin 2 current margin.')
    note(142.24,'Keep the built-in touchscreen, CSI camera and SDIO C6 on the P4. J3 pins 4 and 6 share its onboard bus.')
    note(149.86,'Set GPIO3 / GPIO4 to a separate 100 kHz I2C bus. Check pull-ups. GPIO5 is active high when open.')
    note(157.48,'P4 firmware port required. No other harness contacts. See POWER.md for staged tests and power limits.')
    (root/'P4-harness.kicad_sch').write_text(f'(kicad_sch(version 20231120)(generator "eeschema")(uuid {uid("root")})(paper "A4")(title_block(title "Tricorder / P4 bench harness")(rev "A"))(lib_symbols '+ '\n'.join(lib)+')\n'+'\n'.join(parts)+'(sheet_instances(path "/"(page "1"))))\n')

if __name__=='__main__':
    generate()
