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
for name,eye,center,width in [('keepers',(6,-170,69),(0,57,20),93),
                              ('harness',(5,-88,178),(0,39,13),124)]:
    for o in s.objects:
        if o.type not in ('MESH','FONT'): continue
        visible=o.name.startswith(('Radar ','Camera ','OV camera','J12 AT','J12 solder','ToF ',
                                    'Lens ','Optical glass','FPC route','Sense '))
        if name=='harness':
            visible |= o.name.startswith(('J12 ','J13 ','Carrier','XIAO','USB C','PCF main','U6 PCF'))
        o.hide_render=not visible
    cam.location=eye
    cam.rotation_euler=(Vector(center)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=width
    s.render.filepath=str(root/'renders'/(name+'.png'))
    b.ops.render.render(write_still=True)
    if name=='keepers':
        saved={o:o.location.copy() for o in s.objects if ' keeper' in o.name}
        s.render.resolution_x,s.render.resolution_y=1024,576
        s.cycles.samples=3
        s.render.use_persistent_data=True
        folder=root/'build/frames-depth'
        folder.mkdir(exist_ok=True,parents=True)
        for i in range(36):
            t=i/35
            a=t*t*(3-2*t)
            cam.location=(6+35*(1-a),-170,69+64*(1-a))
            cam.rotation_euler=(Vector(center)-cam.location).to_track_quat('-Z','Y').to_euler()
            cam.data.ortho_scale=width+6*(1-a)
            for o,base in saved.items():
                o.location=base+Vector((0,-23*(1-a),0))
            s.render.filepath=str(folder/f'clip{i:02}.png')
            b.ops.render.render(write_still=True)
        s.render.resolution_x,s.render.resolution_y=1280,720
        s.cycles.samples=8
