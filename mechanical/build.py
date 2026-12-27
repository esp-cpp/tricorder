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
boolean(deck,cyl('Light port',(-23,56,33),3,12))
for i in range(5):
    boolean(deck,rounded('Air',13+3*i,51,33,1.6,11,12,.75,black))
for side in (-1,1):
    for j in range(3):
        boolean(deck,box('Sensor channel',(43*side,48,17.6+j*4.2),(10,17,2.6),black,1.2))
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
# Embossed emergency lens pocket in the inner door face.
boolean(leaf,rounded('Pocket',22,-84,17.6,18,17,4,1.3,black))
keys=[]
for i,x in enumerate((-20.32,0,20.32)):
    y=-35.56
    boolean(deck,rounded('Key guide',x,y,14,15.6,10.6,7,2,black))
    cap=rounded('Key '+str(i+1),x,y,14,15,10,4.6,1.75,cream)
    soften(cap,.35)
    boolean(cap,rounded('Retainer',x,y,11.35,17.6,12.5,1.3,2,face),'UNION')
    boolean(cap,cyl('Stem',(x,y,8.55),2.35,5.1),'UNION')
    keys.append(cap)
    box('B3F-1000',(x,y,3.35),(6,6,3.5),black,.25)
    cyl('Tact',(x,y,5.5),1.75,.8,metal)
for o in (shell,deck,leaf,keys[0]):export(o)

box('XIAO',(0,53.34,3.9),(17.8,21,1.6),black,.3)
box('USB C',(0,61.5,6.3),(9,8,3.2),metal,.6)
for x,y,w,h,n in [(19,51,17,18,'SHT31'),(-23,56,14,12,'BH1750'),(-20,-10,18,18,'LIS3DH')]:
    z=8 if y<0 else 27
    box(n,(x,y,z),(w,h,1.6),green,.2)
    box('Sensor',(x,y,z+2),(4,4,2),black,.2)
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
for x,w,u,v in [(-28,12,'ACPT','POOL'),(-9,22,'INTRSHP','TRICRDR')]:
    T(x,-86,w,17,cream,1)
    T(x,-86,w-3,.4,black,2)
    L(u,x,-82,2.9,black);L(v,x,-90,2.8,black)
for i,ch in enumerate('EMRG'):L(ch,6,-76.5-5*i,4.8,silver)
T(22,-84,22,21,charcoal,1)
T(22,-84,18,17,glass,2)
T(22,-85,10,9,red,3)
T(22,-82,8,1,orange,4)
L('IMAGE RECORD',-17,-106,2.8,silver)
L('LIBRARY B',19,-106,2.8,silver)
for i,t in enumerate(['FWD','RVS','I','E']):
    x=-26+i*17.5
    T(x,-118,15.6,18,cream,1)
    L(t,x,-114 if i<2 else -118,3.5 if i<2 else 7,black)
    if i<2:
        T(x,-118,13,.4,black,2)
        L(['INPUT','ERASE'][i],x,-122,2.9,black)
T,L=panel(-144.5,10.2,239,m.pi/4)
T(-27,0,16,12,black,0,2)
T(-30,0,4,7,red,1)
L('ID',-24,-2,3.2)
T(10,0,52,12,black,0,2)
L('TR-580  TRICORDER VII',10,2,3.65)
L('S T A R F L E E T    R + D     /     E S P P',10,-2.4,2.15,silver)
# Crop the graphic around the physical pocket. Print its lens as an insert.
for o,x,y in art:
    if x==22 and o.location.y < -70:
        if o.dimensions.x>19:
            boolean(o,rounded('Window',22,-84,17.7,18,17,1,1.3,black))
        else:o.location.z-=2.1
    if x==0 and o.location.y==-84 and o.dimensions.x>70:
        boolean(o,rounded('Window',22,-84,17.7,18,17,1,1.3,black))
# Check the rigid leaf against the two fixed print parts through a half turn.
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
def tree(obj,transform):
    mesh=obj.data
    return BVHTree.FromPolygons([transform @ obj.matrix_world @ v.co for v in mesh.vertices],
                                [p.vertices[:] for p in mesh.polygons])
fixed=[tree(o,Matrix.Identity(4)) for o in (deck,shell,*keys)]
pivot=Matrix.Translation((0,-62.5,17.5))
b.context.view_layer.update()
for deg in range(181):
    motion=pivot @ Matrix.Rotation(m.radians(-deg),4,'X') @ pivot.inverted()
    moving=tree(leaf,motion)
    assert not any(moving.overlap(ob) for ob in fixed),deg
print('Hinge sweep passed')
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
b.ops.wm.save_as_mainfile(filepath=str(root/'mechanical/Tricorder.blend'),compress=True)
def render(name):
    s.render.filepath=str(root/'renders'/(name+'.png'));b.ops.render.render(write_still=True)
render('survey')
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
moving_parts=[o for o in s.objects if o==leaf or (o.type in ('MESH','FONT') and o.location.y<-66)]
for o in moving_parts:o.matrix_world=motion @ o.matrix_world
cam.data.ortho_scale=195
cam.location=(185,-250,400);aim(cam,(0,4,9))
render('closed')
for o in moving_parts:o.matrix_world=motion.inverted() @ o.matrix_world
cam.matrix_world=original
for obj in s.objects:
    if obj.type in ('MESH','FONT') and (obj.location.z>12 or obj in keys or obj==leaf or obj.location.y<-60):obj.hide_render=True
cam.location=(0,0,500);cam.rotation_euler=(0,0,0);cam.data.ortho_scale=155
render('inside')
for obj in s.objects:
    if obj.type in ('MESH','FONT') and obj.location.z>=0:obj.hide_render=True
render('power')
