"""Run in Blender background mode. Millimetres, deck at Z=15."""
import bpy as b, math as m, bmesh
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.unit_settings.system='METRIC'
s.unit_settings.scale_length=.001
s.unit_settings.length_unit='MILLIMETERS'
def mat(name,h,rough=.42,metal=0):
    a=b.data.materials.new(name); a.use_nodes=True
    c=[(i/255)**2.2 for i in bytes.fromhex(h)]+[1]
    p=a.node_tree.nodes['Principled BSDF'].inputs
    p['Base Color'].default_value=c;p['Roughness'].default_value=rough;p['Metallic'].default_value=metal
    a.diffuse_color=c
    return a
body=mat('Midnight','747579'); face=mat('Slate','86888a'); black=mat('Elastomer','242429')
orange=mat('Tangerine','ff632d'); light=mat('Ivory','f1ecdc'); mint=mat('Ice','7eeed8')
glass=mat('Glass','091022',.19); green=mat('PCB','136763'); metal=mat('Nickel','989ca5',.27,.8)
def active(o):
    b.ops.object.select_all(action='DESELECT');o.select_set(True);b.context.view_layer.objects.active=o
def apply(o,mod):
    active(o);b.ops.object.modifier_apply(modifier=mod.name)
def finish(o,n,a,r=0):
    o.name=n;o.data.materials.append(a)
    if r:
        mod=o.modifiers.new('Fillet','BEVEL');mod.width=r;mod.segments=5
        apply(o,mod)
    return o
def box(n,p,d,a=body,r=0):
    b.ops.mesh.primitive_cube_add(size=1,location=p);o=b.context.object;o.dimensions=d
    b.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return finish(o,n,a,r)
def cyl(n,p,r,h,a=black,f=0,side=False):
    b.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=h,location=p,rotation=(-m.pi/2 if side else 0,0,0))
    o=b.context.object;b.ops.object.transform_apply(location=False,rotation=True,scale=True)
    return finish(o,n,a,f)
def boolean(o,c,op='DIFFERENCE'):
    mod=o.modifiers.new('Tool','BOOLEAN');mod.object=c;mod.operation=op;mod.solver='EXACT'
    apply(o,mod);b.data.objects.remove(c,do_unlink=True)
def label(t,x,y,z,size,a=light):
    b.ops.object.text_add(location=(x,y,z));o=b.context.object;o.name=t
    o.data.body=t;o.data.align_x='CENTER';o.data.align_y='CENTER';o.data.size=size;o.data.extrude=.025;o.data.materials.append(a)
    return o
def export(o):
    bm=bmesh.new();bm.from_mesh(o.data)
    print(o.name,bm.calc_volume(signed=True),[tuple(e.verts[0].co) for e in bm.edges if not e.is_manifold][:8])
    assert len(bm.faces) and all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name
    bm.free();active(o)
    b.ops.wm.stl_export(filepath=str(root/'mechanical/print'/(o.name+'.stl')),export_selected_objects=True)
def rounded(n,x,y,z,w,h,t,r,a):
    v=[]
    for u,k in [(1,1),(-1,1),(-1,-1),(1,-1)]:
        angle=m.atan2(k,u)-m.pi/4
        for i in range(17):
            q=angle+i*m.pi/32
            v.append((u*(w/2-r)+r*m.cos(q),k*(h/2-r)+r*m.sin(q)))
    N=len(v);mesh=b.data.meshes.new(n)
    mesh.from_pydata([(i,j,l) for l in (-t/2,t/2) for i,j in v],[],[list(reversed(range(N))),list(range(N,N*2))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)])
    o=b.data.objects.new(n,mesh);s.collection.objects.link(o);o.location=(x,y,z)
    return finish(o,n,a)
def soften(o,r):
    mod=o.modifiers.new('Edge radius','BEVEL');mod.width=r;mod.segments=6;mod.limit_method='ANGLE'
    apply(o,mod)

gold=mat('Apricot','ffb447'); lilac=mat('Amethyst','b59aff'); red=mat('Signal','fe394c')
cream=mat('Transfer ivory','d8cdac')
lit=mat('Signal green','63ff94')
def profile(name,width,points,material):
    # Counterclockwise YZ polygon, swept across the instrument.
    n=len(points)
    mesh=b.data.meshes.new(name)
    mesh.from_pydata([(x,y,z) for x in (-width/2,width/2) for y,z in points],[],
        [list(reversed(range(n))),list(range(n,n*2))]+
        [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
    obj=b.data.objects.new(name,mesh);s.collection.objects.link(obj)
    return finish(obj,name,material)
def bank(o,y,z,angle=m.pi/4):
    o.rotation_euler.x=angle
    o.location.y+=y;o.location.z+=z
    return o
shell=rounded('Housing',0,4,-1.5,88,126,27,5,body)
soften(shell,3.7)
boolean(shell,rounded('Pocket',0,4,1,82,120,26,3,black))
boolean(shell,box('USB',(0,65,6.5),(18,12,10),black,1.5))
deck=rounded('Fascia',0,4,13.5,88,126,3,5,face)
soften(deck,.65)
for x in [-37,37]:
    for y in [-52,7]:
        boolean(shell,cyl('Boss',(x,y,-.25),4.6,24.5),'UNION')
        boolean(shell,cyl('Pilot',(x,y,8),1,12))
        boolean(deck,cyl('Clear',(x,y,14),1.5,9))
        boolean(deck,cyl('Seat',(x,y,15),2.7,2.5))
        cyl('M2.5',(x,y,14.35),2.35,1,black,.22)
        box('Drive',(x,y,14.88),(2.5,.45,.1),metal)
# Carrier datum: top left (-30.48,63.5), top copper at Z=1.6.
board=box('Carrier',(0,6.35,.8),(60.96,114.3,1.6),green,.2)
for x in (-26.67,26.67):
    for y in (38.1,-24.13,-45.72):
        boolean(shell,cyl('Standoff',(x,y,-6.4),3.45,12.8),'UNION')
        boolean(shell,cyl('Pilot',(x,y,-3),1,10))
        boolean(board,cyl('Hole',(x,y,0),1.4,6))
        cyl('M2.5 board screw',(x,y,2.35),2.3,1.5,metal,.3)
# Rounded low fences around an insulated pack. No fasteners over the pouch.
for x in (-20.5,20.5):
    boolean(shell,box('Fence',(x,-19,-10.5),(2,59,6),body,.65),'UNION')
for y in (-51,13):
    for x in (-12,12):
        boolean(shell,box('Stop',(x,y,-10.5),(11,2,6),body,.6),'UNION')
box('Protected 1S 2000 mAh',(0,-19,-8),(36,60,7),metal,1.5)
box('Pack insulation',(0,-19,-4.3),(35,59,.4),gold,.18)
box('MAX17048',(0,36,-10.7),(25.7,20.3,1.6),green,.3)
for x in (-8,8):box('JST PH',(x,36,-7.1),(8,8,5.6),light,.35)
boolean(shell,box('Switch slot',(42,22,-5),(9,11,4.6),black,.6))
box('SPST',(38,22,-5),(6,14,6),black,.45)
box('Battery slider',(43,24,-5),(5,4,3.8),red,.35)
# Full-width scanner crown. The 45 degree ramp carries the status OLED.
nose=profile('Crown',88,[(11,14),(67,14),(67,34),(31,34)],face)
boolean(nose,box('Shoulders',(0,35,13),(88.01,64,42),face,6),'INTERSECT')
boolean(nose,rounded('Rear contour',0,4,24,87.99,125.98,36,5,face),'INTERSECT')
boolean(deck,nose,'UNION')
boolean(deck,profile('Hollow',81,[(13,10),(63.8,10),(63.8,30.8),(32.5,30.8),(13,11.3)],black))
boolean(deck,bank(rounded('Status',0,0,0,24,17.6,14,1,black),21.5,24.5))
bank(box('OLED',(0,0,0),(28,18,4),glass,.4),25.45,20.55)
boolean(deck,rounded('Monitor',9,-9,15,30,30,10,1,black))
box('Display',(9,-9,10),(34,34,4),glass,.4)
# Rev K. The USB edge stays at Y67. All three sensors point along +Y.
boolean(deck,cyl('Optical path',(12,65,22.5),6.35,10,side=True))
boolean(deck,cyl('Flush rebate',(12,67,22.5),7.6,1.6,side=True))
bezel=cyl('Lens gasket',(12,66.53,22.5),7.45,.56,black,.1,True)
boolean(bezel,cyl('Aperture',(12,66.5,22.5),6.42,3,side=True))
head=[bezel,
      box('J12 AT581X antenna',(-19.2,57,19.5),(39,1.6,9),green,.18),
      box('Radar rear parts',(-19.2,54.7,19.5),(34,2.8,8),black,.24),
      box('OV camera flex end',(12,59.75,22.5),(14,1.8,14),green,.15),
      cyl('Camera lens',(12,63.35,22.5),5.6,5.35,black,.25,True),
      cyl('Optical glass',(12,66.2,22.5),4.6,.3,glass,.08,True),
      cyl('Lens pupil',(12,66.42,22.5),2.9,.13,black,.04,True),
      box('Sense mezzanine',(0,52.8,8.9),(17.8,20,1.4),green,.25),
      box('Sense connector',(0,49,6.05),(13,4.5,2.6),black,.2),
      box('Camera FPC socket',(0,55.5,10.45),(15,3,1.6),cream,.18),
      box('U6 PCF8574DW',(0,10.16,2.935),(7.5,10.3,2.63),black,.35)]
# Bend envelope, with lateral fan-out under the amplifier tray. Endpoints
# are fit datums until the supplied Sense flex and connector are measured.
verts=[]
for x,y,z in [(0,57.1,10.6),(3,58.8,10.9),(7,59.5,11.6),(10,59.75,13),(12,59.75,15.39)]:
    verts.extend([(x-6,y,z),(x+6,y,z)])
mesh=b.data.meshes.new('Camera tail')
mesh.from_pydata(verts,[],[(i,i+1,i+3,i+2) for i in range(0,8,2)])
tail=b.data.objects.new('FPC route allowance',mesh)
s.collection.objects.link(tail);mesh.materials.append(gold)
mod=tail.modifiers.new('Film','SOLIDIFY');mod.thickness=.12
apply(tail,mod)
head.append(tail)
# Pololu 3417, long edge along X. Rear solder tails face the speaker.
boolean(deck,box('ToF clear path',(30,65,22.5),(13.8,10,10.8),black,.8))
head.extend([box('ToF 3417',(30,60.4,22.5),(17.8,1.6,12.7),green,.16),
             box('ToF VL53L5CX',(30,61.98,22.5),(3.5,1.5,6.4),black,.15)])
for z in (21,24):
    head.append(cyl('ToF optical channel',(30,62.80,z),.83,.1,glass,.02,True))
for i in range(7):
    head.append(cyl('ToF solder',(21.11+1.27+2.54*i,59.35,27.55),.48,.48,gold,.04,True))
# Rev K. Three independently removable rear plates. All fasteners enter
# from -Y. Machine screws never bear on a board or enter the front wall.
keepers=[]
mounts=[]
def block_bounds(x0,x1,y0,y1,z0,z1):
    return box('Seat',((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0),face)
def plate(name,back,points):
    # Back means the exposed face, 1.6 mm before the plate's bearing face.
    n=len(points)
    mesh=b.data.meshes.new(name)
    verts=[(x,y,z) for y in (back,back+1.6) for x,z in points]
    mesh.from_pydata(verts,[],[list(range(n)),list(reversed(range(n,2*n)))]+[
        [j,(j+n),((j+1)%n+n),(j+1)%n] for j in range(n)])
    o=b.data.objects.new(name+' keeper',mesh)
    s.collection.objects.link(o);mesh.materials.append(orange)
    # Local origin at the plate center for slicers and exploded views.
    active(o);b.ops.object.origin_set(type='ORIGIN_GEOMETRY',center='BOUNDS')
    keepers.append(o)
    return o
def turned(n,x,y,z,profile,material):
    count=40
    verts=[(x+r*m.cos(j*m.tau/count),y+t,z+r*m.sin(j*m.tau/count))
           for t,r in profile for j in range(count)]
    last=len(verts)-count
    faces=[list(range(count)),list(reversed(range(last,last+count)))]
    for k in range(0,last,count):
        for i in range(count):
            j=(i+1)%count
            faces.append([k+i,k+i+count,k+j+count,k+j])
    mesh=b.data.meshes.new(n);mesh.from_pydata(verts,[],faces);mesh.update()
    o=b.data.objects.new(n,mesh);s.collection.objects.link(o);mesh.materials.append(material)
    active(o);b.ops.object.origin_set(type='ORIGIN_GEOMETRY',center='BOUNDS')
    return o
# Plate polygons CCW as seen from the rear. Wide openings clear the
# antenna components, FPC root and the four solder tails.
stations=[
 ('Radar',54.45,[(-39.1,15.45),(-36.7,15.45),(-36.7,24.1),(-1.75,24.1),
          (-1.75,15.45),(.65,15.45),(.65,26.2),(-3,29.5),(-14.9,29.5),(-14.9,25.8),(-31,25.8),(-31,29.5),(-36.5,29.5),(-39.1,26.2)],
          [(-34.7,27.15),(-5.3,27.15)]),
 ('Camera',57.10,[(1.35,18.7),(5,16.2),(17.65,16.2),(17.65,12.12),
          (21.95,12.12),(21.95,14.70),(21.55,15.35),(20.76,16.02),(19.45,18.05),(19.45,28.9),
          (4.8,28.9),(1.35,24.7)],[(3.14,21.8),(19.85,14.12)]),
 ('ToF',57.85,[(22.45,12.12),(38.8,12.12),(38.8,26.05),(36.3,26.05),
          (36.3,18.5),(22.45,18.5)],[(24.65,14.12),(35.5,14.12)])]
# Integral register walls. Each PCB has 0.25 mm lateral clearance.
for dims in [(-39.95,1.23,56.32,64.2,13.8,25.25),
             (3.95,19.98,58.98,64.2,14.38,30.6),
             (20.15,39.92,59.75,64.2,15.1,29.9)]:
    boolean(deck,block_bounds(*dims),'UNION')
for name,back,outline,holes in stations:
    clip=plate(name,back,outline)
    for x,z in holes:
        start=back+1.64
        boolean(deck,cyl('Blind boss',(x,(start+64.6)/2,z),1.97,64.6-start,face,side=True),'UNION')
        boolean(deck,cyl('Pilot',(x,start+1.7,z),1.13,4.2,side=True))
        boolean(clip,turned('Sink',x,back,z,[(-.25,1.95),(.75,.95),(2,.95)],black))
        # Nominal insert body after installation. Knurls displace the pilot wall.
        nut=cyl(name+' insert',(x,start+1.55,z),1.105,3,gold,.045,True)
        boolean(nut,cyl('Thread',(x,start+1.55,z),.82,4,side=True))
        screw=turned(name+' screw',x,back,z,[(.08,1.55),(.86,.77),(4.08,.77)],metal)
        boolean(screw,box('Slot',(x,back+.13,z),(2.5,.55,.39),black))
        head.extend([nut,screw])
        mounts.append((name,x,z,back,clip,screw,nut))
    head.append(clip)
# Clear out the board and optical paths after adding the screw bosses.
for dims in [(-38.95,.55,55.7,57.86,14.75,24.25),
             (-38.05,-.35,57.6,63.79,15.55,23.45),
             (4.75,19.25,58.36,60.71,15.25,29.75),
             (20.85,39.15,59.53,61.26,15.9,29.10),
             (23.1,36.9,61.1,64.6,17.1,27.9)]:
    boolean(deck,block_bounds(*dims))
boolean(deck,cyl('Lens path',(12,62.5,22.5),6.4,4.1,side=True))
boolean(deck,block_bounds(4.75,18.12,58.5,60.48,13.8,16.3))
# 0.54 mm OD insulated leads, rounded through the free volume behind the crown.
def lead(name,ink,points):
    c=b.data.curves.new(name,'CURVE')
    c.dimensions='3D';c.bevel_depth=.27;c.bevel_resolution=2;c.use_fill_caps=True
    path=c.splines.new('POLY')
    pts=[Vector(p) for p in points]
    for _ in range(3):
        pts=[pts[0]]+[a.lerp(b,t) for a,b in zip(pts,pts[1:]) for t in (.25,.75)]+[pts[-1]]
    path.points.add(len(pts)-1)
    for p,v in zip(path.points,pts):p.co=(*v,1)
    o=b.data.objects.new(name,c);s.collection.objects.link(o);c.materials.append(ink)
    active(o);b.ops.object.convert(target='MESH')
    head.append(o)
# Mated, low-profile 0.1 inch socket and removable harness envelopes.
# Tail exit to -X at J12, +Y at J13. Pin 1 identified on the flying half.
for key,x,y,w,d in [('J12',-26.67,13.97,2.45,12.65),('J13',-22.86,29.21,10.1,2.45)]:
    head.append(box(key+' socket',(x,y,4.21),(w,d,5.02),black,.1))
    head.append(box(key+' plug',(x,y,8.13),(w,d,2.68),light,.1))
    head.append(box(key+' stripe',(-26.67,19.05 if key=='J12' else y,9.53),(2,.72,.09),orange))
for i,ink in enumerate([black,red,mint,gold,light]):
    net=['GND','3V3','SDA','SCL','OUT'][i]
    y=19.05-2.54*i
    head.append(cyl('J12 solder '+net,(-30-i*.8,53.12,17+i*1.27),.46,.30,gold,.04,True))
    head.append(cyl('J12 pad '+net,(-26.67,y,1.63),.85,.025,gold))
    lead('J12 wire '+net,ink,[(-28.21,y,8.35),(-30-i*.57,y,8.35),(-31-i*.8,23,8.35+i),
        (-31-i*.8,40,12+i),(-30-i*.8,49,15+i),(-30-i*.8,52.74,17+i*1.27)])
    if i==4:break
    x=-26.67+i*2.54
    head.append(cyl('J13 pad '+net,(x,29.21,1.63),.85,.025,gold))
    lead('J13 wire '+net,ink,[(x,30.76,8.35),(x,32,8.35),(x,34,11),
        (-15+i*1.2,38,14+i*.8),(1,47,20+i*.9),(15,54,21+i*.9),
        (22.38+i*2.54,58.35,21+i*.9),(22.38+i*2.54,58.35,27.55),
        (22.38+i*2.54,59.05,27.55)])
boolean(deck,cyl('Light port',(-23,56,33),3,12))
for i in range(5):
    boolean(deck,rounded('Air',13+3*i,51,33,1.6,11,12,.75,black))
for side in (-1,1):
    for j in range(3):
        if side<0:
            boolean(deck,box('Sensor channel',(-43,48,17.6+j*4.2),(10,15.6,2.6),black,1.2))
        else:
            boolean(deck,box('Speaker port',(43,48,18.8+j*3),(10,12.2,1.75),black,.8))
# Right crown audio cassette. Flat bottom at Z14.2, open toward +X.
cassette=box('Audio cradle',(34.3,48,21.8),(11.8,19.4,15.2),body,.55)
boolean(cassette,box('Rear volume',(36,48,21.8),(11.8,15.8,11.8),black,.27))
boolean(cassette,box('Lead notch',(32.6,39.35,21.8),(3.2,4,2.5),black,.35))
boolean(cassette,box('Tray',(16.9,45.4,15.1),(24.6,23,1.8),body,.42),'UNION')
for y in (35.1,55.7):
    boolean(cassette,box('Edge',(16.9,y,16.6),(21.4,1.65,3.3),body,.35),'UNION')
audio_parts=[cassette]
amp=[]
def module(o):
    amp.append(o);audio_parts.append(o)
module(box('U4 MAX98357A module',(16.9,48,17.3),(19.4,17.8,1.6),green,.32))
module(box('MAX98357A',(16,48,18.7),(3.2,3.2,1.15),black,.16))
for x in (11,21):
    for y in (44,47,50):
        module(box('Bypass',(x,y,18.6),(2,1.1,.95),metal,.13))
for i in range(7):module(cyl('Audio pad',(9.28+2.54*i,40.6,18.14),.85,.1,gold))
for x in (14.4,19.4):module(cyl('BTL pad',(x,54.6,18.14),1.25,.1,gold))
for part in amp:part.location.y-=2.6
speaker=box('LS1 CDS-15118B-L100',(38.55,48,21.8),(3,15,11),black,.4)
audio_parts.append(speaker)
def membrane(name,x,w,h,material):
    o=rounded(name,0,0,0,w,h,.08,2,material)
    o.rotation_euler.y=m.pi/2;o.location=(x,48,21.8);audio_parts.append(o)
membrane('Surround',40.09,9,13,metal)
membrane('Diaphragm',40.17,7.4,11.4,body)

# Two short interleaved hinges on the shoulder line.
def axle(x,length,r,a=metal):
    o=cyl('Barrel',(x,-62.5,17.5),r,length,a)
    o.rotation_euler.y=m.pi/2
    return o
leaf=profile('Flip shield',87.6,[(-154,0),(-66,0),(-66,17.7),(-137,17.7),(-154,.7)],face)
boolean(leaf,box('Radius',(0,-109,14),(87.5,94,26),face,5.5),'INTERSECT')

for x in (-25,25):
    for offset in (-9,9):
        boolean(deck,box('Bridge',(x+offset,-59.7,14.6),(7.5,8,4.5),face,.4),'UNION')
        boolean(deck,axle(x+offset,7.6,3.1),'UNION')
    boolean(leaf,box('Neck',(x,-66,15.85),(9.2,8,3.4),face,.35),'UNION')
    boolean(leaf,axle(x,9.4,3.05),'UNION')
    for part in (leaf,deck):boolean(part,axle(x,30,1.22))
    axle(x,26,1)
# Rear-access expansion bay, face skin 2.3, PCB top at Z=8.5.
boolean(leaf,rounded('Bay',0,-101.75,6.7,79,67.5,17.4,2,black))
lid=rounded('Door back',0,-101.75,2.1,78.35,66.85,2.2,1.8,body)
pcb=box('Door PCB',(0,-101.75,7.7),(76.2,63.5,1.6),green,.25)
for x in (-34.29,34.29):
    for y in (-73.81,-101.75,-129.69):
        boolean(leaf,cyl('Post',(x,y,12.3),3.05,7.6),'UNION')
        boolean(leaf,cyl('Pilot',(x,y,11.25),1,7))
        boolean(lid,cyl('Spacer',(x,y,4.9),3,4),'UNION')
        boolean(lid,cyl('Clear',(x,y,4),1.4,9))
        boolean(lid,cyl('Recess',(x,y,1),2.6,2.6))
        boolean(pcb,cyl('NPTH',(x,y,8),1.4,4))
        cyl('Rear screw',(x,y,1.7),2.3,1.15,black,.1)
# Through slots facing one another, unobstructed center span between pins.
boolean(shell,box('FFC mouth',(0,-57.5,6),(15,9,14),black,1))
boolean(leaf,box('FFC mouth',(0,-67,10),(15,7,10.5),black,.9))
remote=[]
locations=[(-27,-81,'ACPT'),(-27,-91,'POOL'),(-10,-81,'INTRSHP'),(-10,-91,'TRICRDR'),
           (22,-85,'EMRG'),(-26,-113,'FWD'),(-26,-124,'INPUT'),(-9,-113,'RVS'),
           (-9,-124,'ERASE'),(9,-118,'I'),(26,-118,'E')]
for i,(x,y,t) in enumerate(locations):
    boolean(leaf,rounded('Guide',x,y,17,13.2,7.2,5,1.3,black))
    cap=rounded('Door key' if not i else 'Key '+t,x,y,16.55,12.6,6.6,3.3,1,red if i==4 else cream)
    soften(cap,.23)
    boolean(cap,rounded('Foot',x,y,14.85,14.4,8.1,1.1,3.8,face),'UNION')
    boolean(cap,cyl('Tip',(x,y,13.75),1.9,1.7),'UNION')
    remote.append(cap)
    box('Door SW'+str(i+1),(x,y,10.25),(6,6,3.5),black,.2)
    cyl('Tact',(x,y,12.4),1.75,.8,metal)
for x in (-16.51,16.51):box('PCF door',(x,-101.75,9.825),(10.3,7.5,2.65),black,.35)
for x in (-16.51,15.24):box('PCF main',(x,10.16,2.935),(7.5,10.3,2.63),black,.35)
# Prewired chip LEDs behind flush translucent inserts. Coordinates on the local face.
def port(part,x,y,z,w,h,angle=0):
    boolean(part,bank(rounded('Lamp',x,0,0,w,h,10,.65,black),y,z,angle))
    bank(rounded('Diffuser',x,0,0,w-.2,h-.2,1,.5,light),y+.55*m.sin(angle),z-.55*m.cos(angle),angle)
    bank(box('LED',(x,0,0),(1.6,.8,.7),gold,.1),y+1.6*m.sin(angle),z-1.6*m.cos(angle),angle)
for j in range(4):port(deck,-21,4-j*8,15,10.5,3.4)
for x in (-20.32,0,20.32):port(deck,x,-48.7,15,7.8,3.4)
port(deck,-28,20.086,23.086,5,3.5,m.pi/4)
port(deck,-26,35,34,4.2,1.9)
port(deck,-20.5,34.5,34,2.4,4.6)
for y in (48,54):port(deck,9.3,y,34,2.8,3)
port(leaf,31,-85,17.7,2.8,4)
# Bore from the ID face to the bay. Seat the LED near the opening.
port(leaf,-30,-144.5,10.2,4,7,m.pi/4)
boolean(leaf,box('ID leads',(-30,-137,7.6),(4.5,13,3.6),black,.45))
# Blind pockets open into the two bays. Keep both artwork surfaces intact.
boolean(deck,box('Hall recess',(33,-14,12.4),(4.7,3.95,3),black,.22))
hall=box('U5 DRV5032FALPG',(33,-14,13),(4.1,3.4,1.6),black,.22)
wake_parts=[hall]
for dx in (-1.27,0,1.27):
    wake_parts.append(box('Hall pin',(33+dx,-10,12.48),(.37,4.95,.25),metal,.06))
boolean(deck,box('Hall lead relief',(33,-10,12),(4,5.2,1.6),black,.12))
boolean(leaf,cyl('Magnet seat',(33,-111,15.3),2.2,3))
magnet=cyl('M1 N42 4x1',(33,-111,16.15),2,1,metal,.09)
# Opposed disc pairs in the bezel lands. Two more pairs face along the normal
# across the open stop, well outside the dynamic ribbon corridor.
fixed_discs=[]
moving_discs=[]
for side in (-1,1):
    x=38*side
    boolean(deck,cyl('Catch boss',(x,-42.5,15.68),4.25,1.96,face,.28),'UNION')
    boolean(deck,cyl('Catch seat',(x,-42.5,16.1),3.2,3.28))
    fixed_discs.append(cyl('Closure body',(x,-42.5,15.55),3,2,metal,.075))
    boolean(leaf,cyl('Keeper seat',(x,-82.5,17.28),3.2,2.56))
    moving_discs.append(cyl('Closure door',(x,-82.5,16.85),3,1.5,metal,.075))
    x=21*side
    # Work in the common mating plane, then rotate the cheeks into print datums.
    from mathutils import Matrix
    pivot=Matrix.Translation((0,-62.5,17.5))
    def cheek(o,sign):
        b.context.view_layer.update()
        o.matrix_world=pivot @ Matrix.Rotation(m.radians(8*sign),4,'X') @ pivot.inverted() @ o.matrix_world
        return o
    for sign,target,material,discs in [(-1,shell,body,fixed_discs),(1,leaf,face,moving_discs)]:
        block=box('Angled stop',(23*side,-63.5-sign*3.75,6.35),(28.8,7.44,10.9),material,.48)
        cheek(block,sign)
        if sign>0: boolean(block,box('Trim',(0,-57.88,7),(85,20,28)),'INTERSECT')
        boolean(target,block,'UNION')
        boolean(target,cheek(cyl('Stop seat',(x,-63.5-sign*.45,6.5),4.2,2.6,side=True),sign))
        discs.append(cheek(cyl('Detent '+('door' if sign>0 else 'body'),(x,-63.5-sign*.925,6.5),4,1.5,metal,.07,True),sign))
keys=[]
for i,x in enumerate((-20.32,0,20.32)):
    y=-35.56
    boolean(deck,rounded('Key guide',x,y,14,15.6,10.6,7,2,black))
    cap=rounded('Key '+str(i+1),x,y,14,15,10,4.6,1.75,cream)
    soften(cap,.35)
    boolean(cap,rounded('Retainer',x,y,11.35,17.6,12.5,1.3,2,face),'UNION')
    boolean(cap,cyl('Stem',(x,y,8.55),2.35,5.1),'UNION')
    keys.append(cap)
    box('B3FS-1000P',(x,y,3.35),(6,6,3.5),black,.25)
    cyl('Tact',(x,y,5.5),1.75,.8,metal)
for o in (shell,deck,leaf,keys[0],lid,remote[0],cassette,*keepers):export(o)

box('XIAO',(0,53.34,3.9),(17.8,21,1.6),black,.3)
box('USB C',(0,61.5,6.3),(9,8,3.2),metal,.6)
for x,y,w,h,n in [(19,48,17,18,'SHT31'),(-23,56,14,12,'BH1750')]:
    z=27
    box(n,(x,y,z),(w,h,1.6),green,.2)
    box('Sensor',(x,y,z+2),(4,4,2),black,.2)
# Adafruit 4554, mounting centers per the open Eagle layout. Upper pair
# clamps a printed bridge to two isolated NPTHs above the cell bay.
for x in (-16.51,3.81):
    boolean(board,cyl('M2 clearance',(x,22.86,.8),1.15,5))
bracket=box('IMU bridge',(-6.35,22.86,5.3),(24.7,4.4,1.4),body,.22)
for x in (-16.51,3.81):
    boolean(bracket,box('Seat',(x,15.9,5.3),(4,15,1.4),body,.18),'UNION')
    boolean(bracket,cyl('Foot',(x,22.86,3.4),2.25,3.6,body,.12),'UNION')
    boolean(bracket,cyl('Clearance',(x,22.86,4),1.2,8))
export(bracket)
imu=rounded('ICM20948 J4',-6.35,16.51,6.8,25.4,17.78,1.6,2.54,green)
for x in (-16.51,3.81):
    for y in (10.16,22.86):
        boolean(imu,cyl('Clear',(x,y,6.8),1.25,4))
    screw=cyl('IMU screw',(x,22.86,8.38),1.9,1.56,metal,.12)
    boolean(screw,box('Slot',(x,22.86,9.1),(4.5,.52,.6)))
    cyl('IMU shank',(x,22.86,2.6),1,10,metal)
    b.ops.mesh.primitive_cylinder_add(vertices=6,radius=2.31,depth=1.6,location=(x,22.86,-.8))
    nut=finish(b.context.object,'IMU nut',metal)
    boolean(nut,cyl('Thread',(x,22.86,-.8),1.01,3))
box('IMU detail chip',(-6.35,16.51,8.14),(4,4,1.08),black,.1)
for x in (-16.51,3.81):
    box('IMU detail QT',(x,16.51,9.1),(4.4,6.1,3),light,.14)
box('J4 socket',(12.7,21.9075,3.1),(4.3,6.1,3),light,.12)
box('QT plug main',(17.10,21.9075,3.1),(4.5,4.7,2.55),cream,.15)
box('QT plug IMU',(8.26,16.51,9.1),(4.5,4.7,2.55),cream,.15)
# Rounded 4-wire service loop, both sockets facing +X.
for i,ink in enumerate((black,red,mint,gold)):
    d=i-1.5
    lead('QT lead '+('GND','V33','SDA','SCL')[i],ink,[
        (19.35,21.9075+d,3.1),(24,21.9075+d,3.1),(32,21.9075+d,3.9),
        (35+d,21+d,5),(35+d,18+d,7.5),(32,16.51+d,9.1),
        (20,16.51+d,9.1),(10.51,16.51+d,9.1)])
    head.pop()
box('FPC antenna',(-40,34,1),(1,37,10),gold)
# Flat layouts, with local coordinates for each sloped panel.
art=[]
def panel(y0,z0,offset,angle=0):
    def place(o,x,y,h):
        o.location.y=y0+y*m.cos(angle)-h*m.sin(angle)
        o.location.z=z0+y*m.sin(angle)+h*m.cos(angle)
        o.rotation_euler.x=angle
        art.append((o,x,offset-y))
        return o
    def tile(x,y,w,h,a,l=0,r=.75):
        return place(rounded('Inlay',x,0,0,w,h,.045,min(r,w*.48,h*.48),a),x,y,.04+l*.055)
    def text(t,x,y,size,a=light,l=2):
        return place(label(t,x,0,0,size,a),x,y,.05+l*.055)
    return tile,text
charcoal=mat('Panel','373638')
silver=mat('Aluminium','c6c4b9')
dim=mat('Smoked lens','555558')
# Sensor crown
T,L=panel(0,34,78)
T(0,39,78,1.3,black)
T(-24,34.5,13,6.6,black,0,1.6)
T(-26,35,4.2,1.6,red,1)
T(-20.5,34.5,2.2,4.6,lit,1)
for x in (-29,-17):T(x,56,2.6,10,black)
for y in (50.5,61.5):T(-23,y,14.6,1.5,black)
for x in (6,29):T(x,51,3,13,black)
for y in (43.5,58.5):T(17.5,y,26,2,black)
for y in (48,54):T(9.3,y,2.8,3,orange,1)
# Chamfer with functional status screen
T,L=panel(21.5,24.5,56,m.pi/4)
for d in [-1,1]:T(d*23,0,21.7,19,black,0,1.5)
for d in [-1,1]:T(0,d*9.45,24,1.3,black)
for i,t in enumerate(['PWR','F1','I','E']):
    x=[-28,-18,18,28][i]
    T(x,0,8,11,cream,1)
    L(t,x,2 if i<2 else 0,2.6 if i<2 else 5.5,black)
    if i==0:T(x,-2,5,3.6,red,2)
    if i==1:L('F2',x,-2,2.6,black)
for i,t in enumerate(['BAT 82%','3.98 V','RADIO / 2G','-58 DBM']):
    bank(label(t,0,0,0,2.4,mint),24.0+(4.05-i*2.7)*.707,22.0+(4.05-i*2.7)*.707)
# Control bay
T,L=panel(0,15,84)
T(-20,-9,28,36,black,0,2)
T(29,-9,10,36,black)
for y in (7.5,-25.5):T(9,y,32,3,black)
for x in (-7.5,25.5):T(x,-9,3,30,silver,1,.05)
for y in (7.5,-25.5):T(9,y,36,3,silver,1,.05)
for i,t in enumerate(['ALPHA','BETA','GAMMA','DELTA']):
    y=4-i*8
    T(-21,y,12,3.5,lit if i==2 else dim,1)
    L(t,-21,y-3.5,2.6)
for i,(t,a) in enumerate([('FIELD   /   07',orange),('23.6 C',gold),('48.2 % RH',mint),('362 LX',lilac),('12  -8  998',orange)]):
    label(t,10,2-i*5.45,12.06,3.3,a)
    rounded('LCD bar',-3,2-i*5.45,12.07,1.8,4.8,.08,.3,a)
T(0,-28.45,68,2.9,black)
T(0,-47.5,68,12,black)
for x,w in [(-31,6),(-10.16,4.5),(10.16,4.5),(31,6)]:T(x,-35.6,w,12,black)
for i,t in enumerate(['MODE','HOLD','RF']):
    x=-20.32+i*20.32
    L(t,x,-43.7,3)
    T(x,-48.7,8.2,3.5,[orange,red,lit][i],1)
L('DEVICE INPUT',0,-28.55,2.3)
# Inside of the wedge door
T,L=panel(0,17.7,88)
T(0,-84,74,28,black,0,2)
T(0,-117,74,29,black,0,2)
L('COM TRANSMISSION',-14,-74,2.8,silver)
for i,ch in enumerate('EMRG'):L(ch,6,-76.5-5*i,4.8,silver)
T(31,-85,2.8,4,red,2)
L('IMAGE RECORD',-17,-106,2.8,silver)
L('LIBRARY B',19,-106,2.8,silver)
for o,x,y in art:
    if x==0 and o.location.y in (-84,-117):
        for kx,ky,t in locations:
            if abs(o.location.y-ky)<14:
                boolean(o,rounded('Cut',kx,ky,17.7,13.2,7.2,1,1.3,black))
for x,y,t in locations:
    lab=label(t,x,y,18.22,2.15 if len(t)>5 else 2.7,black)
    art.append((lab,x,88-y))
T,L=panel(-144.5,10.2,239,m.pi/4)
T(-27,0,16,12,black,0,2)
T(-30,0,4,7,red,1)
L('ID',-24,-2,3.2)
T(10,0,52,12,black,0,2)
L('TR-580  TRICORDER VII',10,2,3.65)
L('S T A R F L E E T    R + D     /     E S P P',10,-2.4,2.15,silver)
# Check the rigid leaf against the two fixed print parts through the 164 degree travel.
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
def tree(obj,transform):
    mesh=obj.data
    return BVHTree.FromPolygons([transform @ obj.matrix_world @ v.co for v in mesh.vertices],
                                [p.vertices[:] for p in mesh.polygons])
import sys
sys.path.insert(0,str(root/'mechanical'))
import flex
def ribbon(deg):
    path=flex.run(deg)
    vertices=[(x,z.real,z.imag) for z in path for x in (-5.1,5.1)]
    faces=[(i,i+1,i+3,i+2) for i in range(0,len(vertices)-2,2)]
    return vertices,faces
def cable(deg):
    mesh=b.data.meshes.new('FFC')
    verts,faces=ribbon(deg)
    mesh.from_pydata(verts,[],faces)
    o=b.data.objects.new('FFC flexible span',mesh)
    s.collection.objects.link(o)
    o.data.materials.append(gold)
    mod=o.modifiers.new('Film','SOLIDIFY');mod.thickness=.15;mod.offset=0
    return o
b.context.view_layer.update()
# Exercise the retaining flanges below the face, clear of the rest stop.
guides=tree(leaf,Matrix.Identity(4))
# Mating contacts within this group are intentional. Probe all external solids.
def check_qt():
    group=[o for o in s.objects if o.type=='MESH' and o.name.startswith(('IMU ','ICM20948','QT ','J4 socket'))]
    for o in group:
        geom=tree(o,Matrix.Identity(4))
        for other in s.objects:
            if other.type!='MESH' or other in group or other==board:continue
            if other.name.startswith('SMD J4') and o.name=='J4 socket':continue
            if other.location.y < -60:continue
            assert not geom.overlap(tree(other,Matrix.Identity(4))),(o.name,other.name)
        if o.name.startswith('QT lead'):
            for other in group:
                if other==o or other.name.startswith('QT plug'):continue
                assert not geom.overlap(tree(other,Matrix.Identity(4))),(o.name,other.name)
    print('J4, IMU, bracket and STEMMA QT harness clearance passed')
ics=[tree(o,Matrix.Identity(4)) for o in s.objects if o.name.startswith('PCF door')]
for cap in remote:
    for travel in (.02,.1,.25,.4):
        pushed=tree(cap,Matrix.Translation((0,0,-travel)))
        assert not pushed.overlap(guides),(cap.name,travel)
        assert not any(pushed.overlap(ic) for ic in ics),cap.name
print('All 11 door keys clear the guides, posts and expander bodies')
for item in audio_parts:
    bounds=tree(item,Matrix.Identity(4))
    for obstacle in [deck,shell,board]+[o for o in s.objects if o.name.startswith(('SHT31','OLED','Sensor','XIAO','USB C','LED','Diffuser'))]:
        assert not bounds.overlap(tree(obstacle,Matrix.Identity(4))),(item.name,obstacle.name)
    if item!=cassette:
        assert not bounds.overlap(tree(cassette,Matrix.Identity(4))),item.name
for i,obj in enumerate(head):
    mesh=tree(obj,Matrix.Identity(4))
    for part in [deck,shell,board,*audio_parts,*head[:i]]+[o for o in s.objects if o.name.startswith(('SHT31','BH1750','OLED','Sensor','XIAO','USB C','LED','Diffuser','Display','PCF main'))]:
        assert not mesh.overlap(tree(part,Matrix.Identity(4))),(obj.name,part.name)
    assert max((obj.matrix_world @ v.co).y for v in obj.data.vertices)<67
assert 63.8-57.8>=5
print('Flush Sense camera, AT581X, VL53L5CX, U6, crown and audio clearance passed')
for part in wake_parts:
    for obstacle in (deck,shell,board,*keys):
        assert not tree(part,Matrix.Identity(4)).overlap(tree(obstacle,Matrix.Identity(4))),part.name
for obstacle in (leaf,pcb,*remote):
    assert not tree(magnet,Matrix.Identity(4)).overlap(tree(obstacle,Matrix.Identity(4))),obstacle.name
for disc in fixed_discs+moving_discs:
    for obstacle in ((shell,deck,*keys) if disc in fixed_discs else (leaf,lid,pcb,*remote)):
        assert not tree(disc,Matrix.Identity(4)).overlap(tree(obstacle,Matrix.Identity(4))),(disc.name,obstacle.name)
fixed=[tree(o,Matrix.Identity(4)) for o in (deck,shell,*keys,*wake_parts,*fixed_discs)]
gaps=[]
pivot=Matrix.Translation((0,-62.5,17.5))
b.context.view_layer.update()
for deg in range(16,181):
    motion=pivot @ Matrix.Rotation(m.radians(-deg),4,'X') @ pivot.inverted()
    verts,faces=ribbon(deg)
    foil=BVHTree.FromPolygons(verts,faces,epsilon=.15)
    assert not any(foil.overlap(ob) for ob in fixed),('fixed flex',deg)
    gaps.append((motion @ magnet.location-hall.location).length)
    for part in (leaf,lid,magnet,*moving_discs,*remote):
        moving=tree(part,motion)
        assert not foil.overlap(moving),("moving flex",deg,part.name)
        assert not any(moving.overlap(ob) for ob in fixed),(part.name,deg)
assert abs(gaps[-1]-5.85)<.01 and min(gaps)==gaps[-1] and gaps[-21]>15
print('Hall center distances at closed, 20 degrees open and open',gaps[-1],gaps[-21],gaps[0])
for i,(a,d) in enumerate(zip(fixed_discs,moving_discs)):
    if i%2==0: assert abs((motion @ d.location-a.location).length-2.6)<.01
    else: assert abs((pivot @ Matrix.Rotation(m.radians(-16),4,"X") @ pivot.inverted() @ d.location-a.location).length-1.85)<.01
print('Hinge sweep and both pairs of magnetic catches passed')
open_flex=cable(16)
# Reuse the actual inlay coordinates in millimetres on an A4 sheet.
def ink(o):
    return '#'+bytes(round(255*v**(1/2.2)) for v in o.data.materials[0].diffuse_color[:3]).hex()
with (root/'mechanical/decals.svg').open('w') as out:
    print('<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297">',file=out)
    for o,x,y in art:
        x=105+x
        if o.name.startswith('Inlay'):
            w,h,_=o.dimensions
            print(f'<rect x="{x-w/2:.3f}" y="{y-h/2:.3f}" width="{w:.3f}" height="{h:.3f}" rx="{min(2,w/2,h/2):.3f}" fill="{ink(o)}"/>',file=out)
        if o.type=='FONT':
            if o.data.body in [t for _,_,t in locations] and y>150:
                print(f'<rect x="{x-6.3}" y="{y-3.3}" width="12.6" height="6.6" rx="1" fill="{ink(remote[4] if o.data.body=="EMRG" else remote[0])}"/>',file=out)
            print(f'<text x="{x}" y="{y+o.data.size*.28}" font-family="Arial,sans-serif" text-anchor="middle" font-size="{o.data.size*.86}" fill="{ink(o)}">{o.data.body}</text>',file=out)
    print('<path d="M80 254h50" stroke="black" stroke-width=".3"/><text x="105" y="260" text-anchor="middle" font-size="3">50 mm / PRINT AT 100%</text></svg>',file=out)
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
b.ops.object.camera_add(location=(78,-275,510))
cam=s.camera=b.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=248;cam.data.clip_end=2500
aim(cam,(0,-42,10))
s.world=b.data.worlds.new('Studio');s.world.color=(.36,.42,.55)
for p,e,w in [((-180,-150,310),1550000,210),((120,220,160),1150000,155),((0,-50,-280),900000,180)]:
    b.ops.object.light_add(type='AREA',location=p);o=b.context.object;o.data.energy=e;o.data.shape='DISK';o.data.size=w;aim(o,(0,0,0))
s.render.engine='CYCLES';s.cycles.samples=10;s.cycles.use_denoising=True
s.render.resolution_x=1024;s.render.resolution_y=1280
s.render.film_transparent=True
s.view_settings.view_transform='Khronos PBR Neutral'
for screen in b.data.screens:
    for ar in screen.areas:
        if ar.type=='VIEW_3D':
            ar.spaces.active.region_3d.view_perspective='CAMERA'
            ar.spaces.active.shading.color_type='MATERIAL'
            ar.spaces.active.overlay.show_overlays=False
active(deck)
b.context.preferences.filepaths.save_version=0
# Populate visible copper from the Rev M pad map. Keep small details out of draft STLs.
import csv
with (root/'mechanical/board_pads.csv').open() as f:
    for row in csv.DictReader(f):
        door=row['board']=='Door'
        x=float(row['right_mm'])-(38.1 if door else 30.48)
        y=(-70 if door else 63.5)-float(row['down_mm'])
        z=8.5 if door else 1.6
        ref=row['ref']
        if not door and ref=='J10':cyl('J10 tail',(x,y,-.6),.47,1.2,metal)
        if float(row['drill_mm']):continue
        w,h=float(row['width_mm']),float(row['height_mm'])
        box('SMD '+ref,(x,y,z+.08),(w,h,.16),gold if ref.startswith('D') else metal)
        if ref.startswith(('R','C')) and row['pad']=='1' and (door or ref not in ('R1','R2')):
            bulk=h>1.2
            box('SMD '+ref,(x,y+(1.575 if bulk else .95),z+.45),(w*.88,2.9 if bulk else 1.85,.82),cream if ref.startswith('C') else black)
b.context.view_layer.update()
check_qt()
moving_parts=[o for o in s.objects if o in (leaf,lid,*moving_discs) or (o.type in ('MESH','FONT') and o.location.y<-66)]
opened=pivot @ Matrix.Rotation(m.radians(-16),4,'X') @ pivot.inverted()
for o in moving_parts:
    o['flat_matrix']=[v for row in o.matrix_world for v in row]
    o.matrix_world=opened @ o.matrix_world
b.context.view_layer.update()
b.ops.wm.save_as_mainfile(filepath=str(root/'mechanical/Tricorder.blend'),compress=True)
def render(name):
    s.render.filepath=str(root/'renders'/(name+'.png'));b.ops.render.render(write_still=True)
if '--geometry-only' in sys.argv: sys.exit(0)
render('survey')
normal=cam.matrix_world.copy()
cam.location=(118,236,135);aim(cam,(0,47,16));cam.data.ortho_scale=132
s.render.resolution_x,s.render.resolution_y=1152,810
render('flush')
deck.hide_render=True
render('flush_inside')
deck.hide_render=False
cam.matrix_world=normal
cam.data.ortho_scale=248
s.render.resolution_x,s.render.resolution_y=1024,1280
b.context.view_layer.update()
original=cam.matrix_world.copy()
cam.location=(0,-42,500);cam.rotation_euler=(0,0,0)
render('front')
cam.location=(490,-150,230);aim(cam,(0,-42,10))
s.render.resolution_x,s.render.resolution_y=1440,760
cam.data.ortho_scale=260
render('profile')
cam.location=(490,-42,10);aim(cam,(0,-42,10))
s.render.resolution_y=485
render('side')
s.render.resolution_x,s.render.resolution_y=1024,1280
cam.matrix_world=original
for o in moving_parts:o.matrix_world=motion @ opened.inverted() @ o.matrix_world
cam.data.ortho_scale=195
cam.location=(185,-250,400);aim(cam,(0,4,9))
open_flex.hide_render=True
folded=cable(180)
render('closed')
folded.hide_render=True
open_flex.hide_render=False
for o in moving_parts:o.matrix_world=opened @ motion.inverted() @ o.matrix_world
cam.matrix_world=original
for obj in s.objects:
    if obj.type in ('MESH','FONT') and (obj.location.z>12 or obj in keys or obj==leaf or obj.location.y<-60):obj.hide_render=True
cam.location=(0,0,500);cam.rotation_euler=(0,0,0);cam.data.ortho_scale=155
render('inside')
for obj in s.objects:
    if obj==pcb or obj==open_flex or obj.name.startswith(('PCF door','Door SW','Tact')):
        obj.hide_render=False
cam.location=(45,-145,285);aim(cam,(0,-79,5));cam.data.ortho_scale=139
render('link')
cam.location=(0,0,500);cam.rotation_euler=(0,0,0);cam.data.ortho_scale=155
open_flex.hide_render=True
for obj in s.objects:
    if obj.type in ('MESH','FONT') and obj.location.z>=0:obj.hide_render=True
render('power')
# Isolate the acoustic parts for an exploded installation view.
for obj in s.objects:
    if obj.type in ('MESH','FONT'):obj.hide_render=obj not in audio_parts
for obj in amp:obj.location.z+=11
for obj in audio_parts:
    if obj not in amp and obj!=cassette:obj.location.x+=13
cam.location=(128,-100,129);aim(cam,(29,48,22))
s.render.resolution_x,s.render.resolution_y=1280,800
cam.data.ortho_scale=68
render('audio')

# Detail of the seated switch and disc in the closed position, housings hidden.
for obj in s.objects:
    if obj.type in ('MESH','FONT'):obj.hide_render=obj not in (*wake_parts,magnet)
magnet.matrix_world=motion @ opened.inverted() @ magnet.matrix_world
cam.location=(57,17,36);aim(cam,(33,-12,15.5));cam.data.ortho_scale=17
render('hall')
