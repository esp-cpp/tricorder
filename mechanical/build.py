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
body=mat('Midnight','54576a'); face=mat('Slate','838698'); black=mat('Elastomer','111621')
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

gold=mat('Apricot','ffbe66'); lilac=mat('Amethyst','b59aff'); red=mat('Signal','fe394c')
shell=rounded('Housing',0,0,-1.5,88,134,27,8,body)
soften(shell,1.8)
boolean(shell,rounded('Pocket',0,0,1,82,128,26,5,black))
boolean(shell,box('USB',(0,65,-4),(18,12,11),black,1.5))
deck=rounded('Fascia',0,0,13.5,88,134,3,8,face)
soften(deck,.65)
for x in [-37,37]:
    for y in [-60,60]:
        boolean(shell,cyl('Boss',(x,y,-.2),5,24.4),'UNION')
        boolean(shell,cyl('Pilot',(x,y,8),1,12))
        boolean(deck,cyl('Clear',(x,y,14),1.5,9))
        boolean(deck,cyl('Seat',(x,y,15),2.7,2.5))
        cyl('M2.5',(x,y,14.35),2.35,1,black,.22)
        box('Drive',(x,y,14.88),(2.5,.45,.1),metal)
for x,y,w,h in [(-10,32,30,30),(-15,-12,24,14)]:
    boolean(deck,rounded('Window',x,y,14,w,h,7,1,black))
    box('Display',(x,y,10),(w+4,h+4,4),glass,.4)
for i in range(6):
    boolean(deck,rounded('Air',20+i*2.8,28,14,1.55,18,9,.75,black))
boolean(deck,cyl('Light port',(28,44,14),3,8))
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
leaf=rounded('Flip shield',0,-111,19,83,71,3,6,body)
soften(leaf,.65)
boolean(leaf,box('Neck',(0,-75,19),(41,9,2.9)),'UNION')
boolean(leaf,axle(0,41.2,3.9),'UNION')
boolean(leaf,axle(0,90,1.25))
boolean(leaf,rounded('Recess',0,-111,21,74,59,2.4,4,black))
for o in (shell,deck,leaf):export(o)
axle(0,74,1,metal)
box('Tricorder PCB',(0,42.41,-8.2),(50.8,43.18,1.6),green,.3)
box('XIAO',(0,53.84,-5.6),(17.8,21,1.6),black,.3)
box('USB C',(0,61.5,-3.25),(9,8,3.2),metal,.6)
for x,y,w,h,n in [(27,28,17,18,'SHT31'),(28,44,14,12,'BH1750'),(0,-36,20,20,'LIS3DH')]:
    box(n,(x,y,8),(w,h,1.6),green,.2)
    box('Sensor',(x,y,10),(4,4,2),black,.2)
box('FPC antenna',(-40,26,1),(1,37,10),gold)
# Painted graphics and display previews
def tile(x,y,w,h,a,z=15.06):
    return rounded('Inlay',x,y,z,w,h,.1,min(w/2-.01,h/2-.01,2),a)
tile(0,55,62,7,black)
label('T R I C O R D E R     /     S C I E N C E',-4,55,15.16,2.55)
for i,a in enumerate([red,orange,gold]):tile(20+i*4,55,3,4,a,15.17)
for x in [-31,11]:
    for i in range(8):tile(x,45-3.7*i,4,2.6,[black,black,lilac,gold][i%4])
for i,(t,a) in enumerate([('FIELD   /   07',orange),('23.6 C',gold),('48.2 % RH',mint),('362 LX',lilac),('12  -8  998',orange)]):
    label(t,-9,43-i*5.45,12.06,3.3,a)
    tile(-22,43-i*5.45,1.8,4.8,a,12.07)
label('ENV',27,14,15.14,3,black)
tile(0,7,80,3,black)
for i,t in enumerate(['RADIO  /  2G','-58 DBM','MOTION MG','12 -8 998']):label(t,-15,-7.6-3*i,12.06,2.4,mint)
tile(17,-12,33,17,black)
for i in range(3):
    for j in range(5):tile(5+j*6,-7-i*5,5,3,[orange,lilac,face,gold,red][(i+j)%5],15.18)
tile(0,-40,68,30,black)
for i,t in enumerate(['ATM','RAD','AUX']):
    x=-21+i*21
    tile(x,-34,19,10,[gold,lilac,red][i],15.19)
    label(t,x,-34,15.28,4,black)
    for j in range(4):tile(x-7.5+j*5,-46,3.8,8,face if j else orange,15.19)
tile(0,-111,73,58,black,19.87)
for i in range(12):
    tile(-28+i*5,-91,3.7,10,[red,gold,lilac,face][i//3],20)
for i,t in enumerate(['01    ATMOSPHERE','02    RADIOMETRY','03    INERTIAL','04    SPECTRUM']):
    y=-103-i*8
    tile(-26,y,10,6,[orange,gold,lilac,mint][i],20)
    label(t,0,y,20,3.1)
    tile(24,y,11,1,face,20)
label('E S P P     /     S U R V E Y     0 7',0,-134,20,2.8,gold)
# Check the rigid leaf against the two fixed print parts through a half turn.
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
def tree(obj,transform):
    mesh=obj.data
    return BVHTree.FromPolygons([transform @ obj.matrix_world @ v.co for v in mesh.vertices],
                                [p.vertices[:] for p in mesh.polygons])
fixed=[tree(o,Matrix.Identity(4)) for o in (deck,shell)]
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
for obj in s.objects:
    if obj.type in ('MESH','FONT') and obj.location.z>12:obj.hide_render=True
cam.location=(0,0,500);cam.rotation_euler=(0,0,0);cam.data.ortho_scale=155
render('inside')
