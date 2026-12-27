"""Generate the carrier in KiCad 10's Python. Units for placement: half a tenth inch."""
import pcbnew as p, uuid, os, heapq, math, collections, json
os.chdir(os.path.dirname(os.path.abspath(__file__)))
def uid(s):return str(uuid.uuid5(uuid.NAMESPACE_URL,'tricorder/'+s))
parts={}
def add(ref,name,signals,positions,pins=''):
    nets=signals.split()
    parts[ref]=(name,nets,positions,pins.split() if pins else nets)
    assert len(nets)==len(positions)
def dip(x,y,w,n):
    return [(x,y+2*i) for i in range(n)]+[(x+w,y+2*i) for i in reversed(range(n))]
add('U1','XIAO-ESP32S3','DC RST - CS SDA SCL TX_KEY HOLD CLK RF MOSI V33 GND -',dip(18,2,12,7),'D0 D1 D2 D3 D4 D5 D6 D7 D8 D9 D10 3V3 GND 5V')
for i,name in enumerate(['SSD1306','SHT31','BH1750','LIS3DH']):
    add('J'+str(i+1),name,'GND V33 SDA SCL',[(3+i*9+2*j,30) for j in range(4)])
add('J5','ST7789','DC RST CS GND V33 CLK MOSI',[(18+2*j,21) for j in range(7)])
for i,bus in enumerate(['SDA','SCL']):
    add('R'+str(i+1),'4k7_DNP','V33 '+bus,[(37+i*4,9),(37+i*4,15)])
add('C1','100nF','V33 GND',[(35,6),(35,4)])
add('C2','10uF','V33 GND',[(22,25),(24,25)])
add('J6','MAX17048','GND V33 SDA SCL',[(39+2*j,30) for j in range(4)])
add('R3','1k','TX_KEY MODE',[(13,15),(13,21)])
# Panel SPST harness in series with gauge JST positive. BAT- is common ground.
add('J7','GAUGE_OUT','CELL GND',[(4,6),(6,6)])
add('J8','POWER_SPST','CELL BAT',[(4,11),(6,11)])
add('J9','XIAO_BAT','BAT GND',[(8,11),(10,11)])
for n,key in enumerate(['MODE','HOLD','RF']):
    add('SW'+str(n+1),'B3F-1000',key+' '+key+' GND GND',
        [(8+n*16+dx/1.27,78+dy/1.27) for dy in (-2.25,2.25) for dx in (-3.25,3.25)],'A1 A2 B1 B2')
holes=[(x,y) for x in (3,45) for y in (20,69,86)]
actual={}
board=p.BOARD()
mm=p.FromMM
def xy(x,y):return p.VECTOR2I(mm(100+1.27*x),mm(70+1.27*y))
for a,b in zip([(0,0),(48,0),(48,90),(0,90)],[(48,0),(48,90),(0,90),(0,0)]):
    l=p.PCB_SHAPE(board);l.SetShape(p.SHAPE_T_SEGMENT);l.SetStart(xy(*a));l.SetEnd(xy(*b));l.SetWidth(mm(.05));l.SetLayer(p.Edge_Cuts);board.Add(l)
nets={};pads=collections.defaultdict(list)
lib=[];items=[];root=uid('root')
for ref,(name,signals,pos,pins) in parts.items():
    fp=p.FOOTPRINT(board);fp.SetReference(ref);fp.SetValue(name);fp.SetFPID(p.LIB_ID('Tricorder',ref))
    x,y=pos[0];fp.SetPosition(xy(x,y));fp.Value().SetVisible(False)
    field=fp.Reference();field.SetTextSize(p.VECTOR2I(mm(.85),mm(.85)));field.SetTextThickness(mm(.14));field.SetPosition(xy(x,y-(3.6 if ref=='C1' else 1.45)))
    fp.SetPath(p.KIID_PATH('/'+root+'/'+uid(ref)))
    board.Add(fp)
    if ref=='U1':
        for a,b in holes:
            drill=p.PAD(fp);drill.SetShape(p.PAD_SHAPE_CIRCLE)
            drill.SetAttribute(p.PAD_ATTRIB_NPTH);drill.SetLayerSet(p.PAD.UnplatedHoleMask())
            drill.SetSize(p.VECTOR2I(mm(2.8),mm(2.8)));drill.SetDrillSize(drill.GetSize())
            drill.SetPosition(xy(a,b));fp.Add(drill)
    idx=list(parts).index(ref); X,Y=45.72+66.04*(idx%5),38.1+45.72*(idx//5)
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
        pad.SetSize(p.VECTOR2I(mm(1.65),mm(1.65)));pad.SetDrillSize(p.VECTOR2I(mm(1.05),mm(1.05)));pad.SetAttribute(p.PAD_ATTRIB_PTH);pad.SetLayerSet(p.PAD.PTHMask());pad.SetPosition(xy(px,py));fp.Add(pad)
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
open('Tricorder.kicad_sch','w').write(f'(kicad_sch(version 20231120)(generator "eeschema")(uuid {root})(paper "A3")(title_block(title "Tricorder  /  Survey carrier")(rev "B1"))(lib_symbols '+ '\n'.join(lib)+')\n'+'\n'.join(items)+'(sheet_instances(path "/"(page "1"))))')
open('Tricorder.kicad_pro','w').write(json.dumps({'meta':{'filename':'Tricorder.kicad_pro','version':1}}))
# Route through-hole pairs on two copper layers, changing sides at pads only.
blocked=[{},{}]
def mark(layer,x,y,r,net):
    for i in range(-r,r+1):
        for j in range(-r,r+1):
            if i*i+j*j<=r*r:
                key=x+i,y+j
                if layer.get(key,net)==net:layer[key]=net
                else:layer[key]='!'
for ref,(_,signals,pos,_) in parts.items():
    for (x,y),net in zip(pos,signals):
        for layer in blocked:mark(layer,round(4*x),round(4*y),4,net)
for x,y in holes:
    for layer in blocked:mark(layer,4*x,4*y,10,'!')
def path(a,b,net):
    def dist(q):return abs(q[0]-b[0])+abs(q[1]-b[1])
    queue=[(dist(a),0,a,l,None) for l in (0,1)]
    prev={}
    while queue:
        _,g,q,l,last=heapq.heappop(queue)
        if (q,l) in prev:continue
        prev[q,l]=last
        if q==b:
            route=[q]
            while q!=a:
                q=prev[q,l];route.append(q)
            return route,l
        x,y=q
        for z in [(x-1,y),(x+1,y),(x,y-1),(x,y+1)]:
            if not(2<=z[0]<=190 and 2<=z[1]<=358) or (z,l) in prev or blocked[l].get(z,net)!=net:continue
            cost=g+1+(0.65 if last and (last[0]!=z[0] and last[1]!=z[1]) else 0)
            heapq.heappush(queue,(cost+dist(z),cost,z,l,q))
edges=[]
for net,nodes in pads.items():
    if net=='GND':continue
    seen=[nodes[0]]
    while len(seen)<len(nodes):
        d,a,b=min((math.dist(a,b),a,b) for a in seen for b in nodes if b not in seen)
        seen.append(b);edges.append((d,net,a,b))
for d,net,a,b in sorted(edges):
    result=path(a,b,net)
    if not result:raise RuntimeError((net,a,b))
    line,l=result
    for x,y in line:mark(blocked[l],x,y,1,net)
    corners=[line[0]]+[v for u,v,w in zip(line,line[1:],line[2:]) if u[0]!=w[0] and u[1]!=w[1]]+[line[-1]]
    for (x,y),(u,v) in zip(corners,corners[1:]):
        t=p.PCB_TRACK(board);t.SetNet(nets[net]);t.SetLayer([p.F_Cu,p.B_Cu][l]);t.SetWidth(mm(.55 if net in ('CELL','BAT') else .22));t.SetStart(actual.get((x,y),xy(x/4,y/4)));t.SetEnd(actual.get((u,v),xy(u/4,v/4)));board.Add(t)
# Assembly markings on the component side
for x,y,legend in [(4,7.6,'+'),(6,7.6,'-'),(8,12.7,'+'),(10,12.7,'-'),(5,12.7,'SW'),
                   (5,2.6,'CELL'),(9,14.3,'BAT'),(24,42,'ESPP   /   SURVEY 07    REV B'),
                   (24,46,'XIAO ESP32-S3    /    1S LiPo'),(24,50,'J1-4,6    GND  3V3  SDA  SCL'),
                   (8,72,'MODE'),(24,72,'HOLD'),(40,72,'RF')]:
    label=p.PCB_TEXT(board);label.SetText(legend);label.SetPosition(xy(x,y));label.SetLayer(p.F_SilkS)
    label.SetTextSize(p.VECTOR2I(mm(.95),mm(.95)));label.SetTextThickness(mm(.15));board.Add(label)
for layer in (p.F_Cu,p.B_Cu):
    zone=p.ZONE(board);zone.SetLayer(layer);zone.SetNet(nets['GND'])
    zone.SetLocalClearance(mm(.25));zone.SetMinThickness(mm(.25))
    zone.SetPadConnection(p.ZONE_CONNECTION_FULL)
    outline=zone.Outline();outline.NewOutline()
    for x,y in [(0,0),(48,0),(48,90),(0,90)]:outline.Append(xy(x,y))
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
