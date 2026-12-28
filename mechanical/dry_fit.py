"""Print unpowered assembly dummies from the Rev L blend and KiCad drill map."""
import bpy as b
import csv
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import datum
datum.restore()

base=Path(__file__).resolve().parent
out=base/'draft'
out.mkdir(exist_ok=True)
with (base/'board_pads.csv').open() as f:
    pads=list(csv.DictReader(f))
scene=b.context.scene

def select(o):
    b.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    b.context.view_layer.objects.active=o

def box(center,size):
    b.ops.mesh.primitive_cube_add(size=1,location=center)
    o=b.context.object
    o.dimensions=size
    b.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return o

def op(o,tool,action='UNION'):
    select(o)
    m=o.modifiers.new('Join','BOOLEAN')
    m.object=tool
    m.operation=action
    m.solver='EXACT'
    b.ops.object.modifier_apply(modifier=m.name)
    b.data.objects.remove(tool,do_unlink=True)

def export(o,name):
    select(o)
    b.ops.wm.stl_export(filepath=str(out/(name+'.stl')),export_selected_objects=True)

def bounds(o):
    coords=list(zip(*[o.matrix_world@v.co for v in o.data.vertices]))
    return [min(a) for a in coords],[max(a) for a in coords]

def block(o,floor=None):
    lo,hi=bounds(o)
    if floor is not None:
        lo[2]=floor-.1
    return box([(a+c)/2 for a,c in zip(lo,hi)],[c-a for a,c in zip(lo,hi)])

def parts(*prefixes):
    return [o for o in scene.objects if o.type=='MESH' and o.name.startswith(prefixes)]

for name,ref,face in [('Main','Carrier',1.6),('Door','Door PCB',8.5)]:
    main=name=='Main'
    lo,hi=bounds(scene.objects[ref])
    board=block(scene.objects[ref])
    tools=[]
    for p in pads:
        if p['board']!=name:continue
        r=p['ref']
        if r!='Mount' and not (r.startswith(('J','LS')) or r in ('U4','U5')):continue
        if r in ('J4','J12','J13'):continue
        x,y=lo[0]+float(p['right_mm']),hi[1]-float(p['down_mm'])
        d=float(p['drill_mm']) if r=='Mount' else 1.3
        b.ops.mesh.primitive_cylinder_add(vertices=24,radius=d/2,depth=4,location=(x,y,face-.8))
        tools.append(b.context.object)
    select(tools[0])
    for t in tools:t.select_set(True)
    b.ops.object.join()
    op(board,tools[0],'DIFFERENCE')
    # Use rigid actuator tops at rest. Fill the header gaps under the stack.
    bodies=parts('PCF main','U6 PCF','B3FS-1000P') if main else parts('PCF door','Door SW')
    for o in bodies:
        op(board,block(o,face))
    buttons=[o for o in parts('Tact') if (o.location.y>-60)==main]
    assert len(buttons)==(3 if main else 11)
    for o in buttons:
        b.ops.mesh.primitive_cylinder_add(vertices=24,radius=1.75,depth=1,
            location=(o.location.x,o.location.y,face+3.8))
        op(board,b.context.object)
    if main:
        op(board,block(scene.objects['XIAO'],face))
        for n in ('Sense mezzanine','Camera FPC socket','J12 stripe','J13 stripe'):
            if 'stripe' in n:
                op(board,block(scene.objects[n.split()[0]+' socket'],face))
                o=scene.objects[n.split()[0]+' plug']
                op(board,block(o,6.7))
            else:
                op(board,block(scene.objects[n],face if 'Sense' in n else 9.58))
        op(board,block(scene.objects['J4 socket'],face))
        op(board,block(scene.objects['QT plug main']))
        # USB shell is lower than the camera connector. Keep the overhang.
        op(board,block(scene.objects['USB C'],4.7))
    export(board,name+' mock')
    if main:
        crop=board.copy()
        crop.data=board.data.copy()
        scene.collection.objects.link(crop)
        op(crop,box((0,18,5),(44,29,16)),'INTERSECT')
        export(crop,'IMU carrier mock')

for n,label in [('Protected 1S 2000 mAh','Cell'),('MAX17048','Gauge'),('Display','TFT'),
                ('OLED','OLED'),('SHT31','Humidity'),('BH1750','Light'),('ICM20948 J4','Motion'),
                ('LS1 CDS-15118B-L100','Speaker'),('U4 MAX98357A module','Amplifier'),('SPST','Switch')]:
    obj=scene.objects[n]
    if label=='Motion':
        mock=obj.copy()
        mock.data=obj.data.copy()
        scene.collection.objects.link(mock)
        for socket in parts('IMU detail'):
            op(mock,block(socket,7.6))
        op(mock,block(scene.objects['QT plug IMU']))
    elif n=='OLED':
        # Local axes give the unrotated display for flat printing.
        mock=box((0,0,2),obj.dimensions)
    else:
        mock=block(obj)
    if n=='MAX17048':
        for jack in parts('JST PH'):
            op(mock,block(jack,-9.9))
    if n in ('SHT31','BH1750','U4 MAX98357A module'):
        z=bounds(obj)[1][2]
        top=scene.objects['MAX98357A'] if n.startswith('U4') else min(parts('Sensor'),key=lambda o:(o.location-obj.location).length)
        op(mock,block(top,z))
    if n=='SPST':
        op(mock,block(scene.objects['Battery slider']))
    export(mock,label+' mock')
