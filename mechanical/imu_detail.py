"""Assembly inserts for the socketed IMU. Run on the saved open model."""
import bpy
from mathutils import Vector, Matrix
from pathlib import Path
from math import pi
s=bpy.context.scene
cam=s.camera
s.render.resolution_x,s.render.resolution_y=1024,576
s.render.resolution_percentage=100
s.render.film_transparent=True
s.render.use_persistent_data=True
s.cycles.samples=2
s.cycles.max_bounces=2
out=Path(__file__).resolve().parents[1]/'build/frames-depth'
out.mkdir(exist_ok=True,parents=True)
base={o:o.matrix_world.copy() for o in s.objects if o.type in ('MESH','FONT')}
pcb=('J4 socket','Carrier','J10 tail','PCF main','U6 PCF','B3FS','XIAO','USB C','SMD ','J13 socket','J12 socket')
groups=[('IMU bridge',),('ICM20948','IMU detail'),('IMU screw','IMU shank'),('IMU nut',),('QT ',)]
for step,key in enumerate(('seat','module','bolted','nuts','inertial')):
    target,eye,width=(-2,17,5),(.31,-.92,.83),60
    if key=='inertial':target,eye,width=(7,19,5),(0,-.53,1),73
    if key=='nuts':target,eye,width=(-5,22,0),(.24,-.3,-1),56
    cam.location=Vector(target)+Vector(eye).normalized()*430
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=width
    for i in range(16):
        t=i/16
        left=1-t*t*(3-2*t)
        for o,m in base.items():
            group=next((j for j,names in enumerate(groups) if o.name.startswith(names)),5)
            o.hide_render='flat_matrix' in o or (group>step and not o.name.startswith(pcb))
            if key=='nuts':o.hide_render=not o.name.startswith(('Carrier','IMU nut','IMU shank'))
            o.matrix_world=m
            if group==step:
                delta=Vector((4*left,0,0)) if step==4 else Vector((0,0,[8,8,11,-4][step]*left))
                rot=Matrix.Rotation(2*pi*t,4,'Z') if step in (2,3) else Matrix.Identity(4)
                o.matrix_world=Matrix.Translation(delta) @ m @ rot
        s.render.filepath=str(out/f'install-{key}-{i:02}.png')
        bpy.ops.render.render(write_still=True)
