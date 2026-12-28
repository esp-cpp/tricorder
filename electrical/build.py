"""Generate the carrier in KiCad 10's Python. Units for placement: half a tenth inch."""
import pcbnew as p, uuid, os, heapq, math, collections, json
os.chdir(os.path.dirname(os.path.abspath(__file__)))
def uid(s):return str(uuid.uuid5(uuid.NAMESPACE_URL,'tricorder/'+('door/' if door else '')+s))
parts={}
def add(ref,name,signals,positions,pins=''):
    nets=signals.split()
    parts[ref]=(name,nets,positions,pins.split() if pins else nets)
    assert len(nets)==len(positions)
def dip(x,y,w,n):
    return [(x,y+2*i) for i in range(n)]+[(x+w,y+2*i) for i in reversed(range(n))]
add('U1','XIAO-ESP32S3-SENSE','DC RST LID_OPEN CS SDA SCL DIN WS CLK BCLK MOSI V33 GND -',dip(18,2,12,7),'D0 D1 D2 D3 D4 D5 D6 D7 D8 D9 D10 3V3 GND 5V')
for i,name in enumerate(['SSD1306','SHT31','BH1750']):
    add('J'+str(i+1),name,'GND V33 SDA SCL',[(3+i*9+2*j,30 if i==0 else 28) for j in range(4)])
# JST SM04B-SRSS-TB. Side entry toward +X. Local coordinates are mm.
jx,jy=34,32.75
add('J4','SM04B-SRSS-TB','GND V33 SDA SCL',[(jx-2/1.27,jy+(1.5-i)/1.27) for i in range(4)])
add('J5','ST7789','DC RST CS GND V33 CLK MOSI',[(18+2*j,21) for j in range(7)])
for i,bus in enumerate(['SDA','SCL']):
    add('R'+str(i+1),'4k7_DNP','V33 '+bus,[(38+i*4,10),(38+i*4,16)])
add('C1','100nF','V33 GND',[(35,6),(35,4)])
add('C2','10uF','V33 GND',[(22,25),(24,25)])
add('J6','MAX17048','GND V33 SDA SCL',[(39+2*j,30) for j in range(4)])
# U4 is a wire harness for the MAX98357A breakout, not a plug-in footprint.
add('U4','MAX98357A_3006','V33 GND GAIN AMP_EN DIN WS BCLK SP_P SP_N',
    [(33+2*j,24) for j in range(7)]+[(42,4),(44,4)],'VIN GND GAIN SD DIN LRC BCLK OUT+ OUT-')
add('LS1','CDS-15118B-L100','SP_P SP_N',[(42,7),(44,7)],'SPK+ SPK-')
add('R3','100k','V33 GAIN',[(32,12),(32,18)])
add('R16','10k','V33 AMP_EN',[(35,12),(35,18)])
add('C5','47uF','V33 GND',[(33,21),(35,21)])
add('C6','100nF','V33 GND',[(32,27),(34,27)])
# Panel SPST harness in series with gauge JST positive. BAT- is common ground.
add('J7','GAUGE_OUT','CELL GND',[(4,6),(6,6)])
add('J8','POWER_SPST','CELL BAT',[(4,11),(6,11)])
add('J9','XIAO_BAT','BAT GND',[(8,11),(10,11)])
for n,key in enumerate(['MODE','HOLD','RF']):
    add('SW'+str(n+1),'B3FS-1000P',key+' '+key+' GND GND',
        [(8+n*16+dx/1.27,78+dy/1.27) for dy in (-2.25,2.25) for dx in (-4,4)],'A1 A2 B1 B2')
import sys
door="--door" in sys.argv
width,height=(60,50) if door else (48,90)
def expander(n,address,pos,ports,cap):
    # PCF8574DW, pin 1 is A0. Leave /INT open, poll over I2C.
    nets=['V33' if address&(1<<i) else 'GND' for i in range(3)]
    nets+=ports[:4]+['GND']+ports[4:]+['-','SCL','SDA','V33']
    add('U'+str(n),'PCF8574DW',' '.join(nets),pos,'A0 A1 A2 P0 P1 P2 P3 VSS P4 P5 P6 P7 INT SCL SDA VDD')
    add('C'+str(8 if n==6 else n+1),'100nF','V33 GND',cap)
def lamp(n,key,x,y):
    # Off-board LED, anode first. Resistor on PCB.
    add('R'+str(n+3),'1k','V33 AN'+str(n),[(x,y),(x,y+6)])
    add('D'+str(n),key,'AN'+str(n)+' '+key,[(x,y+9),(x,y+11)],'A K')
if door:
    parts.clear()
    os.makedirs("Door",exist_ok=True);os.chdir("Door")
    holes=[(x,y) for x in (3,57) for y in (3,25,47)]
    add('J1','FFC_4','GND SDA SCL V33',[(27+2*j,3) for j in range(4)])
    keys=['ACPT','POOL','INTRSHP','TRICRDR','EMRG','FWD','INPUT','RVS','ERASE','I','E']
    centers=[(-27,81),(-27,91),(-10,81),(-10,91),(22,85),(-26,113),(-26,124),(-9,113),(-9,124),(9,118),(26,118)]
    for i,((x,y),signal) in enumerate(zip(centers,keys)):
        add('SW'+str(i+1),'B3FS-1000P',signal+' '+signal+' GND GND',
            [(30+(x+dx)/1.27,(y-70+dy)/1.27) for dy in (-2.25,2.25) for dx in (-4,4)],'A1 A2 B1 B2')
    for n,x in enumerate((10,36)):
        # pin 1 at lower left, pin 16 at upper left
        pos=[(x+2*j,28) for j in range(8)]+[(x+2*j,22) for j in reversed(range(8))]
        expander(n+1,0x24+n,pos,keys[:8] if n==0 else keys[8:]+['ALARM','IDENT','-','-','-'],[(x-3,22),(x-3,24)])
    lamp(1,'ALARM',37,5)
    lamp(2,'IDENT',30,35)
else:
    # Remote TO-92 Hall switch. J11 drives only a high impedance active-high BL enable.
    add('U5','DRV5032FALPG','V33 GND LID_OPEN',[(10,18),(12,18),(14,18)],'VCC GND OUT')
    add('J11','TFT_BL_EN','LID_OPEN GND',[(12,24),(14,24)],'EN GND')
    add('R17','100k','V33 LID_OPEN',[(3,24),(9,24)])
    add('C7','100nF','V33 GND',[(11,15),(13,15)])
    add('J10','FFC_4','GND SDA SCL V33',[(21+2*j,86) for j in range(4)])
    leds=['ALPHA','BETA','GAMMA','DELTA','PAGE','FREEZE','RADIO','PWR','LOW','GOOD','PULSE','USB']
    for i,x in enumerate((8,33)):
        expander(i+2,0x20+i,dip(x,35,6,8),leds[:8] if i==0 else leds[8:]+['MODE','HOLD','RF','AMP_EN'],[(x+9,35),(x+9,37)])
    # Poll the active-high radar output on a third main expander, P0 released.
    expander(6,0x22,dip(21,35,6,8),['MOTION']+['-']*7,[(30,35),(30,37)])
    add('J12','MS58-3909S68U4','GND V33 SDA SCL RAD_OUT',[(3,35+2*i) for i in range(5)],'GND VCC SDA SCL OUT')
    add('R18','1k','RAD_OUT MOTION',[(17,41),(17,47)])
    add('J13','VL53L5CX_3417','GND V33 SDA SCL',[(3+2*i,27) for i in range(4)],'GND VIN SDA SCL')
    add('C9','100nF','V33 GND',[(3,46),(3,48)])
    for i,key in enumerate(leds):lamp(i+1,key,6+3*i,53)
    holes=[(x,y) for x in (3,45) for y in (20,69,86)]
# Rev L. Front copper only for installed passive parts, switches, expanders
# and remote LED landing pads. Keep through holes for structural connections.
smd={} if door else {'J4':(1.55,.6)}
for ref,(name,signals,pos,pins) in list(parts.items()):
    x,y=pos[0]
    if name=='PCF8574DW':
        # TI DW, SOIC-16W. The door rotates the package 90 degrees.
        cx,cy=(x+7,y-3) if door else (x+3,y+7)
        offsets=[(a,b-3.5) for a,order in [(-4.65,range(8)),(4.65,reversed(range(8)))] for b in order]
        pos=[(cx+v,cy-u/1.27) if door else (cx+u/1.27,cy+v) for u,v in offsets]
        smd[ref]=(.6,2.05) if door else (2.05,.6)
    elif ref.startswith('SW'):
        smd[ref]=(1.6,1.4)
    elif ref.startswith(('C','R')):
        cx,cy=[sum(v)/2 for v in zip(*pos)]
        if not door:
            cx,cy={'C3':(16,36),'C4':(41,36),'C8':(29,36),'R18':(17.5,45),
                   'C5':(34,21),'C9':(3,47)}.get(ref,(cx,cy))
        # 0805, with larger 1206 and 1210 ceramic bulk capacitors.
        gap,w,h={'C2':(3.15,1.8,1.4),'C5':(3.15,2.7,1.4)}.get(ref,(1.9,1.4,1.0))
        if door:gap,w,h=1.9,1.4,1.0
        pos=[(cx,cy+i*gap/2.54) for i in (-1,1)]
        smd[ref]=(w,h)
    elif ref.startswith('D'):
        smd[ref]=(1.65,1.65)
    else:
        continue
    parts[ref]=(name,signals,pos,pins)
actual={}
board=p.BOARD()
mm=p.FromMM
def xy(x,y):return p.VECTOR2I(mm(100+1.27*x),mm(70+1.27*y))
for a,b in zip([(0,0),(width,0),(width,height),(0,height)],[(width,0),(width,height),(0,height),(0,0)]):
    l=p.PCB_SHAPE(board);l.SetShape(p.SHAPE_T_SEGMENT);l.SetStart(xy(*a));l.SetEnd(xy(*b));l.SetWidth(mm(.05));l.SetLayer(p.Edge_Cuts);board.Add(l)
nets={};pads=collections.defaultdict(list)
lib=[];items=[];root=uid('root')
for ref,(name,signals,pos,pins) in parts.items():
    fp=p.FOOTPRINT(board);fp.SetReference(ref);fp.SetValue(name);fp.SetFPID(p.LIB_ID('Tricorder',ref))
    x,y=pos[0];fp.SetPosition(xy(x,y));fp.Value().SetVisible(False)
    field=fp.Reference();field.SetTextSize(p.VECTOR2I(mm(.85),mm(.85)));field.SetTextThickness(mm(.14));field.SetPosition(xy(x,y-(3.6 if ref=='C1' else 1.45)))
    if ref=='U4':field.SetPosition(xy(30.5,24))
    if ref=='C6':field.SetPosition(xy(35.5,27))
    if ref=='J13':field.SetPosition(xy(x+5,y-1.55))
    if ref=='J2':field.SetPosition(xy(x+2,y+1.5))
    if ref.startswith(('D','R')) and (door or int(ref[1:])>3 or ref.startswith('D')):
        field.SetPosition(xy(x+1.15,y+.9));field.SetTextSize(p.VECTOR2I(mm(.82),mm(.82)))
        field.SetTextAngle(p.EDA_ANGLE(90,p.DEGREES_T))
    fp.SetPath(p.KIID_PATH('/'+root+'/'+uid(ref)))
    board.Add(fp)
    if ref=='J4':
        # KiCad JST_SH_SM04B-SRSS-TB rotated 90 degrees. Unnumbered hold-downs.
        fp.SetPosition(xy(jx,jy))
        field.SetPosition(xy(jx-3.6,jy))
        for dy in (-2.8,2.8):
            mp=p.PAD(fp);mp.SetShape(p.PAD_SHAPE_ROUNDRECT);mp.SetRoundRectRadiusRatio(.2)
            mp.SetSize(p.VECTOR2I(mm(1.8),mm(1.2)))
            mp.SetAttribute(p.PAD_ATTRIB_SMD);mp.SetLayerSet(p.PAD.SMDMask())
            mp.SetPosition(xy(jx+1.875/1.27,jy+dy/1.27));fp.Add(mp)
        for w,d,layer in [(4.25,6.1,p.F_Fab),(6.56,7.8,p.F_CrtYd)]:
            corners=[xy(jx+u*w/2.54,jy+v*d/2.54) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1),(-1,-1)]]
            for start,end in zip(corners,corners[1:]):
                seg=p.PCB_SHAPE(fp);seg.SetShape(p.SHAPE_T_SEGMENT);seg.SetStart(start);seg.SetEnd(end)
                seg.SetWidth(mm(.05));seg.SetLayer(layer);fp.Add(seg)
        dot=xy(jx-2.8,jy+1.3)
        mark1=p.PCB_SHAPE(fp);mark1.SetShape(p.SHAPE_T_CIRCLE);mark1.SetCenter(dot)
        mark1.SetEnd(dot+p.VECTOR2I(mm(.2),0));mark1.SetWidth(mm(.15));mark1.SetLayer(p.F_SilkS);fp.Add(mark1)
    elif ref in smd:
        cx,cy=[sum(values)/len(values) for values in zip(*pos)]
        if not ref.startswith('D'):
            fp.SetPosition(xy(cx,cy))
            # Moving the footprint also moves the existing reference.
            field.SetPosition(xy(cx,cy) if ref.startswith('SW') else xy(x,y-1.45))
            if ref.startswith(('R','C')):
                field.SetPosition(xy(cx+1.15,cy))
                field.SetTextAngle(p.EDA_ANGLE(90,p.DEGREES_T))
                if ref=='C6':field.SetPosition(xy(35.5,27))
        def outline(w,h,layer):
            a,b=w/2.54,h/2.54
            pts=[xy(cx+i,cy+j) for i,j in [(-a,-b),(a,-b),(a,b),(-a,b),(-a,-b)]]
            for start,end in zip(pts,pts[1:]):
                seg=p.PCB_SHAPE(fp);seg.SetShape(p.SHAPE_T_SEGMENT);seg.SetStart(start);seg.SetEnd(end)
                seg.SetWidth(mm(.05));seg.SetLayer(layer);fp.Add(seg)
        if name=='PCF8574DW':
            outline(10.3 if door else 7.5,7.5 if door else 10.3,p.F_Fab)
            outline(10.8 if door else 11.9,11.9 if door else 10.8,p.F_CrtYd)
            mark1=p.PCB_SHAPE(fp);mark1.SetShape(p.SHAPE_T_CIRCLE)
            dot=xy(x+1.5,y-1.5) if door else xy(x+1.5,y)
            mark1.SetCenter(dot);mark1.SetEnd(dot+p.VECTOR2I(mm(.26),0))
            mark1.SetWidth(mm(.2));mark1.SetLayer(p.F_SilkS);fp.Add(mark1)
        elif ref.startswith('SW'):
            outline(6,6,p.F_Fab);outline(10.1,6.6,p.F_CrtYd)
        elif not ref.startswith('D'):
            wpad,hpad=smd[ref]
            outline(wpad+.45,abs(pos[0][1]-pos[1][1])*1.27+hpad+.45,p.F_CrtYd)
    if ref=='U1':
        for a,b in holes+([] if door else [(11,32),(27,32)]):
            drill=p.PAD(fp);drill.SetShape(p.PAD_SHAPE_CIRCLE)
            drill.SetAttribute(p.PAD_ATTRIB_NPTH);drill.SetLayerSet(p.PAD.UnplatedHoleMask())
            d=2.3 if b==32 else 2.8
            drill.SetSize(p.VECTOR2I(mm(d),mm(d)));drill.SetDrillSize(drill.GetSize())
            drill.SetPosition(xy(a,b));fp.Add(drill)
    idx=list(parts).index(ref); X,Y=45.72+71.12*(idx%7),40.64+53.34*(idx//7)
    h=len(pos)*1.27+1.27;w=12.7 if len(pos)>2 else 6.35
    def prop(key,val,xx,yy,hide=''):
        return f'(property "{key}" "{val}" (at {xx} {yy} 0) (effects (font (size 1.27 1.27)) {hide}))'
    def props(xx,yy):
        return prop('Reference',ref,xx,yy-h-5.08)+prop('Value',name,xx,yy-h-2.54)+prop('Footprint','Tricorder:'+ref,xx,yy,'(hide yes)')
    symbol=f'(symbol "Tricorder:{ref}" (pin_names (offset 1.016)) (in_bom yes)(on_board yes) '+props(0,0)+f'(symbol "{ref}_0_1" (rectangle (start {-w} {h})(end {w} {-h})(stroke(width 0.254)(type default))(fill(type background)))) (symbol "{ref}_1_1" '
    inst=f'(symbol (lib_id "Tricorder:{ref}")(at {X} {Y} 0)(unit 1)(in_bom yes)(on_board yes)(uuid {uid(ref)})'+props(X,Y)
    for j,((px,py),net,pin) in enumerate(zip(pos,signals,pins),1):
        pad=p.PAD(fp);pad.SetNumber(str(j));pad.SetShape(p.PAD_SHAPE_CIRCLE if j>1 else p.PAD_SHAPE_ROUNDRECT)
        if j==1:pad.SetRoundRectRadiusRatio(.32)
        if ref in smd:
            wpad,hpad=smd[ref]
            pad.SetShape(p.PAD_SHAPE_RECT)
            pad.SetSize(p.VECTOR2I(mm(wpad),mm(hpad)))
            pad.SetAttribute(p.PAD_ATTRIB_SMD)
            pad.SetLayerSet(p.PAD.SMDMask())
            if ref.startswith('D'):
                pad.SetLayerSet(p.LSET().AddLayer(p.F_Cu).AddLayer(p.F_Mask))
            fp.SetAttributes(p.FP_SMD)
        else:
            pad.SetSize(p.VECTOR2I(mm(1.65),mm(1.65)))
            pad.SetDrillSize(p.VECTOR2I(mm(1.05),mm(1.05)))
            pad.SetAttribute(p.PAD_ATTRIB_PTH)
            pad.SetLayerSet(p.PAD.PTHMask())
        pad.SetPosition(xy(px,py));fp.Add(pad)
        dy=h-2.54*j;xx=X-w-5.08;yy=Y-dy
        symbol+=f'(pin passive line(at {-w-5.08} {dy} 0)(length 5.08)(name "{pin}"(effects(font(size 1.016 1.016))))(number "{j}"(effects(font(size 1.016 1.016)))))'
        inst+=f'(pin "{j}" (uuid {uid(ref+str(j))}))'
        if net=='-':
            items.append(f'(no_connect(at {xx} {yy})(uuid {uid("nc"+ref+str(j))}))')
            nc=p.NETINFO_ITEM(board,f"unconnected-({ref}-{pin}-Pad{j})");board.Add(nc);pad.SetNet(nc);continue
        items.append(f'(label "{net}"(at {xx} {yy} 180)(effects(font(size 1.27 1.27))(justify right bottom))(uuid {uid("l"+ref+str(j))}))')
        if net not in nets:
            nets[net]=p.NETINFO_ITEM(board,'/'+net);board.Add(nets[net])
        pad.SetNet(nets[net]);key=(round(4*px),round(4*py));actual[key]=xy(px,py);pads[net].append(key)
    lib.append(symbol+'))')
    items.append(inst+f'(instances(project "Tricorder"(path "/{root}"(reference "{ref}")(unit 1)))))')
revision="L-door" if door else "M-main"
title="Door" if door else "Sense, AT581X and VL53L5CX carrier"
if not door:
    for i,line in enumerate([
        'U1 - XIAO ESP32-S3 Sense / stock expansion board and camera socket',
        'Camera FPC stays on U1. No parallel signals leave the module.',
        'XCLK 10    PCLK 13    VSYNC 38    HREF 47    SCCB SDA 40 / SCL 39',
        'D0..7   GPIO 15 17 18 16 14 12 11 48    SD slot empty / CS 21 high',
        'J12 wired radar harness   1 GND   2 3V3   3 SDA   4 SCL   5 OUT',
        'AT581X 0x28    U6 0x22 P0 input    fit local 100 nF at sensor',
        'J4 STEMMA QT to 4554 0x69   1 GND   2 3V3   3 SDA   4 SCL',
        'J13 VL53L5CX 0x29    1 GND    2 VIN 3V3    3 SDA    4 SCL']):
        items.append(f'(text "{line}" (exclude_from_sim no)(at 280 {470+6*i} 0)(effects(font(size 1.4 1.4))(justify left bottom))(uuid {uid("sense"+str(i))}))')
open('Tricorder.kicad_sch','w').write(f'(kicad_sch(version 20231120)(generator "eeschema")(uuid {root})(paper "A1")(title_block(title "Tricorder  /  {title}")(rev "{revision}"))(lib_symbols '+ '\n'.join(lib)+')\n'+'\n'.join(items)+'(sheet_instances(path "/"(page "1"))))')
open('Tricorder.kicad_pro','w').write(json.dumps({'meta':{'filename':'Tricorder.kicad_pro','version':1}}))
# Route through-hole pairs on two copper layers, preferring layer changes at pads.
blocked=[{},{}]
def mark(layer,x,y,r,net):
    for i in range(-r,r+1):
        for j in range(-r,r+1):
            if i*i+j*j<=r*r:
                key=x+i,y+j
                if layer.get(key,net)==net:layer[key]=net
                else:layer[key]='!'
front=set()
for ref,(_,signals,pos,_) in parts.items():
    for (x,y),net in zip(pos,signals):
        if ref not in smd:
            for layer in blocked:mark(layer,round(4*x),round(4*y),4,net)
            continue
        front.add((round(4*x),round(4*y)))
        w,h=smd[ref]
        for a in range(round(x*4)-7,round(x*4)+8):
            for b in range(round(y*4)-7,round(y*4)+8):
                if abs(a*.3175-x*1.27)<w/2+.39 and abs(b*.3175-y*1.27)<h/2+.39:
                    blocked[0][a,b]=net
if not door:
    for a in (11,27):
        for layer in blocked:mark(layer,4*a,128,8,'!')
    for offset in (-9,9):mark(blocked[0],4*jx+6,4*jy+offset,5,'!')
for x,y in holes:
    for layer in blocked:mark(layer,4*x,4*y,10,'!')
def path(a,b,net,via=False):
    def dist(q):return abs(q[0]-b[0])+abs(q[1]-b[1])
    queue=[(dist(a),0,a,l,None) for l in ((0,) if a in front else (0,1))]
    prev={}
    while queue:
        _,g,q,l,last=heapq.heappop(queue)
        if (q,l) in prev:continue
        prev[q,l]=last
        if q==b and (not l or b not in front):
            route=[q]
            while prev[q,l] is not None:
                q,side=prev[q,l]
                if l!=side:
                    route.append(None)
                    l=side
                route.append(q)
            return route[::-1],l
        x,y=q
        if via and (q,1-l) not in prev and 4<x<4*width-4 and 4<y<4*height-4:
            if all((x+i,y+j) not in layer for layer in blocked for i in range(-1,2) for j in range(-1,2)):
                heapq.heappush(queue,(g+10+dist(q),g+10,q,1-l,(q,l)))
        for z in [(x-1,y),(x+1,y),(x,y-1),(x,y+1)]:
            if not(2<=z[0]<=4*width-2 and 2<=z[1]<=4*height-2) or (z,l) in prev or blocked[l].get(z,net)!=net:continue
            cost=g+1+(0.65 if last and (last[0][0]!=z[0] and last[0][1]!=z[1]) else 0)
            heapq.heappush(queue,(cost+dist(z),cost,z,l,(q,l)))
edges=[]
for net,nodes in pads.items():
    if net=='GND':continue
    seen=[nodes[0]]
    while len(seen)<len(nodes):
        d,a,b=min((math.dist(a,b),a,b) for a in seen for b in nodes if b not in seen)
        seen.append(b);edges.append((d,net,a,b))
# Break out the crowded rotatable SOIC pins before closing the surrounding channels.
door_order="I EMRG AN2 V33 POOL ALARM AN1 SCL INPUT FWD E SDA INTRSHP RVS IDENT TRICRDR ERASE ACPT".split()
def priority(e):
    return (door_order.index(e[1]) if door else e[1] not in ('HOLD','RF'), e)
for d,net,a,b in sorted(edges,key=priority):
    result=path(a,b,net,True)
    if not result: raise RuntimeError(f"Unrouted {net} between {a} and {b}")
    route,l=result
    line=[]
    for point in route+[None]:
        if point is not None:
            line.append(point)
            continue
        for x,y in line:mark(blocked[l],x,y,1,net)
        corners=[line[0]]+[v for u,v,w in zip(line,line[1:],line[2:]) if u[0]!=w[0] and u[1]!=w[1]]+[line[-1]]
        for (x,y),(u,v) in zip(corners,corners[1:]):
            t=p.PCB_TRACK(board);t.SetNet(nets[net]);t.SetLayer([p.F_Cu,p.B_Cu][l]);t.SetWidth(mm(.55 if net in ('CELL','BAT') else .22));t.SetStart(actual.get((x,y),xy(x/4,y/4)));t.SetEnd(actual.get((u,v),xy(u/4,v/4)));board.Add(t)
        if line[-1]!=b:
            x,y=line[-1]
            hole=p.PCB_VIA(board);hole.SetNet(nets[net]);hole.SetPosition(xy(x/4,y/4))
            hole.SetWidth(mm(.7));hole.SetDrill(mm(.3));board.Add(hole)
            for layer in blocked:mark(layer,x,y,3,net)
            l=1-l
        line=[]
# Stitch ground returns on both sides of the audio runs. Avoid tracks, pads and holes.
def stitch_ground():
    targets=[(x/4,y/4) for x,y in pads['GND'] if (x,y) in front]
    for X,Y in targets+([(46,14),(33,39),(35,48),(12,31),(36,31),(27,31),(21,31),(30,26),(36,22),(43,21),(28,16),(22,17)] if not door else [])+[(x,y) for x in range(3,width-2,4) for y in range(3,height-2,4)]:
        candidates=[(dx*dx+dy*dy,round(4*X)+dx,round(4*Y)+dy) for dx in range(-9,10) for dy in range(-9,10)]
        for _,x,y in sorted(candidates):
            if not(4<x<4*width-4 and 4<y<4*height-4):continue
            if any((x+i,y+j) in layer for layer in blocked for i in range(-1,2) for j in range(-1,2)):continue
            via=p.PCB_VIA(board);via.SetNet(nets['GND']);via.SetPosition(xy(x/4,y/4))
            via.SetWidth(mm(.7));via.SetDrill(mm(.3));board.Add(via)
            for layer in blocked:mark(layer,x,y,3,'GND')
            break
stitch_ground()
# Assembly markings on the component side
legends=[(4,7.6,'+'),(6,7.6,'-'),(8,12.7,'+'),(10,12.7,'-'),(5,12.7,'SW'),
                   (5,2.6,'CELL'),(9,14.3,'BAT'),

                   (8,72,'MODE'),(24,72,'HOLD'),(40,72,'RF'),(24,83,'GND SDA SCL 3V3')]
if not door:legends += [(5,51,'RADAR'),(13,20,'HALL'),(14,26,'BL EN'),(19,32,'SURVEY M'),(39,19,'I2S AMP'),(43,2.1,'+   -')]
if door:legends=[(30,5,'GND SDA SCL 3V3'),(48,44,'SURVEY L')]
for x,y,legend in legends:
    label=p.PCB_TEXT(board);label.SetText(legend);label.SetPosition(xy(x,y));label.SetLayer(p.F_SilkS)
    label.SetTextSize(p.VECTOR2I(mm(.95),mm(.95)));label.SetTextThickness(mm(.15));board.Add(label)
for layer in (p.F_Cu,p.B_Cu):
    zone=p.ZONE(board);zone.SetLayer(layer);zone.SetNet(nets['GND'])
    zone.SetLocalClearance(mm(.25));zone.SetMinThickness(mm(.25))
    zone.SetPadConnection(p.ZONE_CONNECTION_FULL)
    outline=zone.Outline();outline.NewOutline()
    for x,y in [(0,0),(width,0),(width,height),(0,height)]:outline.Append(xy(x,y))
    board.Add(zone)
p.ZONE_FILLER(board).Fill(board.Zones())
p.SaveBoard(os.path.abspath('Tricorder.kicad_pcb'),board)

os.makedirs('Tricorder.pretty',exist_ok=True)
for fp in board.GetFootprints():
    p.PCB_IO_MGR.FindPlugin(p.PCB_IO_MGR.KICAD_SEXP).FootprintSave(os.path.abspath('Tricorder.pretty'),fp)
open('Tricorder.kicad_sym','w').write('(kicad_symbol_lib(version 20231120)(generator "kicad_symbol_editor")\n'+'\n'.join(lib).replace('(symbol "Tricorder:', '(symbol "')+')')
for prefix,suffix in [('sym','kicad_sym'),('fp','pretty')]:
    open(prefix+'-lib-table','w').write('('+prefix+'_lib_table\n (version 7)\n (lib (name "Tricorder")(type "KiCad")(uri "${KIPRJMOD}/Tricorder.'+suffix+'")(options "")(descr "Tricorder carrier")))\n')

# Refill with full project settings and remove isolated copper.
import subprocess, shutil, sys, tempfile
from pathlib import Path
cli=shutil.which('kicad-cli') or Path(sys.executable).with_name('kicad-cli.exe')
with tempfile.TemporaryDirectory() as tmp:
    subprocess.run([cli,'pcb','drc','--refill-zones','--save-board','--schematic-parity',
                    '--exit-code-violations','-o',str(Path(tmp)/'drc.txt'),'Tricorder.kicad_pcb'],check=True)
