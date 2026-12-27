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
body=mat('Midnight','686971'); face=mat('Slate','a7a8b0'); black=mat('Elastomer','15151c')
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
shell=rounded('Housing',0,0,-1.5,88,134,27,8,body)
soften(shell,1.8)
boolean(shell,rounded('Pocket',0,0,1,82,128,26,5,black))
boolean(shell,box('USB',(0,65,6.5),(18,12,10),black,1.5))
deck=rounded('Fascia',0,0,13.5,88,134,3,8,face)
soften(deck,.65)
for x in [-37,37]:
    for y in [-60,60]:
        boolean(shell,cyl('Boss',(x,y,-.25),5,24.5),'UNION')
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
boolean(shell,box('Switch slot',(42,8,-5),(9,11,4.6),black,.6))
box('SPST',(38,8,-5),(6,14,6),black,.45)
box('Battery slider',(43,10,-5),(5,4,3.8),red,.35)
# Stepped scanner head and deep graphite instrument surround
head=rounded('Sensor hood',0,32,16,76,49,4,5,black)
soften(head,1.15)
boolean(deck,head,'UNION')
boolean(deck,rounded('Recess',-10,32,18.25,34,35,3.5,2,black))
for x,y,w,h in [(-10,32,30,30),(-15,-12,24,14)]:
    boolean(deck,rounded('Window',x,y,15,w,h,11,1,black))
    box('Display',(x,y,10),(w+4,h+4,4),glass,.4)
for i in range(6):
    boolean(deck,rounded('Air',20+i*2.8,28,15,1.55,18,10,.75,black))
boolean(deck,cyl('Light port',(28,44,15),3,10))
for x in [-1,1]:
    for i in range(5):
        boolean(shell,box('Vent',(x*43,-18-i*5,0),(8,2,15),black,.92))
# Hinge barrels share a 2 mm metal pin. Open leaf extends south.
def axle(x,length,r,a=black):
    o=cyl('Barrel',(x,-71,19),r,length,a)
    o.rotation_euler.y=m.pi/2
    return o
for x in [-29,29]:
    boolean(deck,box('Bridge',(x,-68,14.75),(15,9,4.3),face,.6),'UNION')
    boolean(deck,axle(x,15.2,4),'UNION')
boolean(deck,axle(0,90,1.25))
leaf=rounded('Flip shield',0,-106,19,83,61,3,6,body)
soften(leaf,.65)
boolean(leaf,box('Neck',(0,-75,19),(41,9,2.9)),'UNION')
boolean(leaf,axle(0,41.2,3.9),'UNION')
boolean(leaf,axle(0,90,1.25))
boolean(leaf,rounded('Recess',0,-106,21,74,51,2.4,4,black))
# Raised silver inset and fluting on the outside of the door.
boolean(leaf,rounded('Outer plate',0,-106,17.1,74,49,1.5,4,face),'UNION')
for i in range(6):
    boolean(leaf,rounded('Flute',0,-91-2.2*i,16.25,59,1.2,1.5,.55,black))
keys=[]
for i,x in enumerate((-20.32,0,20.32)):
    y=-35.56
    boolean(deck,rounded('Key guide',x,y,14,15.6,10.6,7,2,black))
    cap=rounded('Key '+str(i+1),x,y,14,15,10,4.6,1.75,[gold,lilac,red][i])
    soften(cap,.35)
    boolean(cap,rounded('Retainer',x,y,11.35,17.6,12.5,1.3,2,face),'UNION')
    boolean(cap,cyl('Stem',(x,y,8.55),2.35,5.1),'UNION')
    keys.append(cap)
    box('B3F-1000',(x,y,3.35),(6,6,3.5),black,.25)
    cyl('Tact',(x,y,5.5),1.75,.8,metal)
for o in (shell,deck,leaf,keys[0]):export(o)
axle(0,74,1,metal)
box('XIAO',(0,53.34,3.9),(17.8,21,1.6),black,.3)
box('USB C',(0,61.5,6.3),(9,8,3.2),metal,.6)
for x,y,w,h,n in [(27,28,17,18,'SHT31'),(28,44,14,12,'BH1750'),(20,-10,18,18,'LIS3DH')]:
    box(n,(x,y,8),(w,h,1.6),green,.2)
    box('Sensor',(x,y,10),(4,4,2),black,.2)
box('FPC antenna',(-40,26,1),(1,37,10),gold)
# Painted graphics and display previews
def tile(x,y,w,h,a,z=15.06):
    return rounded('Inlay',x,y,z,w,h,.1,min(w/2-.01,h/2-.01,2),a)
# Mark VII style emitter rail with copper grilles and optical channels
tile(0,61,63,6,black)
for i in range(12):tile(-27.5+i*5,61,4.3,4,red if i%4 else orange,15.18)
for x in [-32,11]:
    for i in range(7):tile(x,45-4.3*i,5,3.1,[gold,orange,red,lilac,face,face,mint][i],18.08)
for x in (-19,0,19):tile(x,52,17,2.5,face,18.08)
tile(-10,12,32,2.5,orange,18.08)
label('EM   /   BIO',27,14,18.14,2.8,light)
for i,(t,a) in enumerate([('FIELD   /   07',orange),('23.6 C',gold),('48.2 % RH',mint),('362 LX',lilac),('12  -8  998',orange)]):
    label(t,-9,43-i*5.45,12.06,3.3,a)
    tile(-22,43-i*5.45,1.8,4.8,a,12.07)
tile(0,3,78,4,black)
for i in range(15):tile(-35+i*5,3,4,1.8,face if i<10 else gold,15.2)
for i,t in enumerate(['BAT 82%','3.98 V','RADIO / 2G','-58 DBM']):label(t,-15,-7.6-3*i,12.06,2.4,mint)
tile(18,-12,35,18,black)
label('PERSONAL   ACCESS',18,-6.5,15.2,2.6)
for i in range(6):
    tile(5.5+i*5,-14,4,7,[lilac,face,orange,red,red,gold][i],15.18)
for i,t in enumerate(['MODE','HOLD','RF']):
    x=-20.32+i*20.32
    tile(x,-25.5,16,4,black)
    label(t,x,-25.5,15.22,3.1)
    for j in range(4):tile(x-6+j*4,-46,3,3.7,black if j else orange)
tile(0,-53,63,6,black)
label('STARFLEET    R + D     /     TR-580     SCIENCE',0,-53,15.2,2.95)
tile(0,-106,73,50,black,19.87)
for i in range(14):tile(-32.5+i*5,-87,4,6,[red,gold,lilac,face][i//4],20)
for i,t in enumerate(['ALPHA','BETA','GAMMA']):
    x=-23+i*23
    tile(x,-96,20,7,[gold,lilac,red][i],20)
    label(t,x,-96,20.15,3.5,black)
for i,t in enumerate(['GEO','MET','BIO','EM']):
    y=-104-i*5.3
    tile(-26,y,13,4.3,[orange,gold,lilac,mint][i],20)
    label(t,-26,y,20.15,3,black)
    for j in range(11):tile(-15+j*4.5,y,3.8,3.7,[face,body,face,gold,lilac,body][(j+i*2)%6],20)
label('U F P      /      E S P P      0 7',0,-126,20,2.8,gold)
# Check the rigid leaf against the two fixed print parts through a half turn.
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
def tree(obj,transform):
    mesh=obj.data
    return BVHTree.FromPolygons([transform @ obj.matrix_world @ v.co for v in mesh.vertices],
                                [p.vertices[:] for p in mesh.polygons])
fixed=[tree(o,Matrix.Identity(4)) for o in (deck,shell,*keys)]
pivot=Matrix.Translation((0,-71,19))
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
    for o in sorted(s.objects,key=lambda o:o.location.z):
        x,y,z=o.location
        if z<15:continue
        x=105+x;y=87-y
        if o.name.startswith('Inlay'):
            w,h,_=o.dimensions
            print(f'<rect x="{x-w/2:.3f}" y="{y-h/2:.3f}" width="{w:.3f}" height="{h:.3f}" rx="{min(2,w/2,h/2):.3f}" fill="{ink(o)}"/>',file=out)
        if o.type=='FONT':
            print(f'<text x="{x}" y="{y+o.data.size*.28}" font-family="Arial,sans-serif" text-anchor="middle" font-size="{o.data.size*.86}" fill="{ink(o)}">{o.data.body}</text>',file=out)
    print('<path d="M80 254h50" stroke="black" stroke-width=".3"/><text x="105" y="260" text-anchor="middle" font-size="3">50 mm / PRINT AT 100%</text></svg>',file=out)
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
b.ops.object.camera_add(location=(115,-235,485))
cam=s.camera=b.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=256;cam.data.clip_end=2500
aim(cam,(0,-36,0))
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
moving_parts=[o for o in s.objects if o==leaf or (o.type in ('MESH','FONT') and o.location.y<-80)]
for o in moving_parts:o.matrix_world=motion @ o.matrix_world
cam.data.ortho_scale=188
aim(cam,(0,0,0))
render('closed')
for o in moving_parts:o.matrix_world=motion.inverted() @ o.matrix_world
cam.matrix_world=original
for obj in s.objects:
    if obj.type in ('MESH','FONT') and (obj.location.z>12 or obj in keys):obj.hide_render=True
cam.location=(0,0,500);cam.rotation_euler=(0,0,0);cam.data.ortho_scale=155
render('inside')
for obj in s.objects:
    if obj.type in ('MESH','FONT') and obj.location.z>=0:obj.hide_render=True
render('power')
