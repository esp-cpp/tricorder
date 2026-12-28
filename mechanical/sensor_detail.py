"""Rear views of the printed keepers and carrier harnesses, millimetres."""
import bpy as b
from pathlib import Path
from mathutils import Vector
s=b.context.scene
cam=s.camera
root=Path(__file__).resolve().parents[1]
s.render.resolution_x,s.render.resolution_y=1280,720
s.render.resolution_percentage=100
s.cycles.samples=8
s.render.film_transparent=True
from mathutils import Matrix
from math import tau

# Section of the detached fascia. Keep every boss and seat in the cutaway.
deck=s.objects['Fascia']
b.ops.mesh.primitive_cube_add(size=1,location=(0,60,21))
crop=b.context.object
crop.dimensions=(82,18,22)
b.ops.object.transform_apply(location=False,rotation=False,scale=True)
b.context.view_layer.objects.active=deck
m=deck.modifiers.new('Section','BOOLEAN')
m.operation='INTERSECT'
m.object=crop
m.solver='EXACT'
b.ops.object.modifier_apply(modifier=m.name)
b.data.objects.remove(crop,do_unlink=True)

def view(eye,center,width):
    cam.location=eye
    cam.rotation_euler=(Vector(center)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=width

def render(path):
    s.render.filepath=str(path)
    b.ops.render.render(write_still=True)

for name,eye,center,width in [('harness',(5,-88,178),(0,39,13),124),
                              ('seats',(6,-170,69),(0,57,20),93),
                              ('keepers',(6,-170,69),(0,57,20),93)]:
    if name=='seats':
        b.ops.object.light_add(type='AREA', location=(0,-120,26))
        lamp=b.context.object
        lamp.data.energy=235000
        lamp.data.size=65
        lamp.rotation_euler=Vector((0,1,0)).to_track_quat('-Z','Y').to_euler()
    for o in s.objects:
        if o.type not in ('MESH','FONT'): continue
        visible=o.name.startswith(('Radar ','Camera ','OV camera','J12 AT','J12 solder','ToF ',
                                    'Lens ','Optical glass'))
        if name=='harness':
            visible |= o.name.startswith(('FPC route','Sense ','J12 ','J13 ','Carrier','XIAO','USB C','PCF main','U6 PCF'))
        elif name=='seats':
            visible=o==deck or ' insert' in o.name
        else:
            visible = o==deck or (visible and not o.name.startswith('Camera FPC'))
        o.hide_render=not visible
    view(eye,center,width)
    render(root/'renders'/(name+'.png'))

s.render.resolution_x,s.render.resolution_y=1024,576
s.cycles.samples=2
s.cycles.max_bounces=3
s.render.use_persistent_data=True
folder=root/'build/frames-depth'
folder.mkdir(exist_ok=True,parents=True)
for num,(key,parts) in enumerate([
        ('Radar',('Radar rear','J12 AT','J12 solder')),
        ('Camera',('OV camera','Camera lens','Lens pupil','Optical glass')),
        ('ToF',('ToF 3417','ToF optical','ToF solder','ToF VL'))]):
    groups=[(key+' screw',),(key+' keeper',),parts]
    saved=[{o:o.matrix_world.copy() for o in s.objects if o.name.startswith(names)} for names in groups]
    for i in range(42):
        a=min(1,i/9)
        view((6+(68 if num!=2 else -68)*a,-170,69+93*a),(0,55,20),93)
        for j,group in enumerate(saved):
            t=min(1,max(0,(i-13*j)/12))
            d=12*t*t*(3-2*t) if j else 2.45*min(1,t*1.5)+12*max(0,3*t-2)
            for o,base in group.items():
                o.hide_render=i>=13*(j+1)
                o.matrix_world=Matrix.Translation((0,-d,0))@base
                if not j:
                    o.matrix_world=o.matrix_world@Matrix.Rotation(-tau*min(7,d/.35),4,'Y')
        render(folder/f'swap{num}-{i:02}.png')
    for group in saved:
        for o,base in group.items():
            o.hide_render=False
            o.matrix_world=base
