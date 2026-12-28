"""Rev L cutaways for the assembly film. Run on the assembled open pose."""
from pathlib import Path
import bpy
from mathutils import Vector, Matrix
import math, sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'mechanical'))
import flex
s=bpy.context.scene
cam=s.camera
s.render.resolution_x,s.render.resolution_y=1024,576
s.render.resolution_percentage=100
s.render.film_transparent=True
s.cycles.samples=6
s.cycles.max_bounces=3
out=root/'build/frames-depth'
out.mkdir(exist_ok=True,parents=True)
def shot(name,target,eye,width,include):
    for o in s.objects:
        if o.type in ('MESH','FONT'):
            o.hide_render=not include(o)
    cam.location=Vector(target)+Vector(eye).normalized()*430
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=width
    s.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)

pcb=('J4 socket','Carrier','J10 tail','PCF main','U6 PCF','B3FS','XIAO','USB C','SMD ','J13 socket','J12 socket')
imu=('ICM20948','IMU ','QT ')
shot('pack',(0,-19,-5),(1,0,0),88,
     lambda o:o.name.startswith(('Carrier','Protected','Pack insulation','J10 tail')))
shot('populated',(0,1,3),(1,-.23,1.8),151,
     lambda o:'flat_matrix' not in o and o.name.startswith(pcb))
shot('controls',(0,-102,21),(.22,-.48,1),143,
     lambda o:'flat_matrix' in o and o.name.startswith(('Door SW','Door PCB','PCF door','SMD ','Tact')))
# Assemble the off-board subassembly before the main board enters the housing.
mount=('IMU bridge','IMU nut')
module=('ICM20948','IMU detail')
fasteners=('IMU screw','IMU shank')
for name,groups in [('seat',mount),('module',mount+module),('bolted',mount+module+fasteners)]:
    shot(name,(-2,17,5),(.31,-.92,.83),60,
         lambda o:'flat_matrix' not in o and o.name.startswith(pcb+groups))
shot('inertial',(7,19,5),(0,-.53,1),73,
     lambda o:'flat_matrix' not in o and o.name.startswith(pcb+imu))
shot('nuts',(-5,22,0),(.24,-.3,-1),56,
     lambda o:o.name.startswith(('Carrier','IMU nut','IMU shank')))
shot('looms',(0,38,14),(0,-.47,1),114,
     lambda o:'flat_matrix' not in o and o.name.startswith(pcb+imu+('J12 ','J13 ','FPC route','Sense ','Camera FPC','OV camera','ToF ','Radar ')))
shot('bridge',(0,-62,10),(.34,-.56,1),99,
     lambda o:o.name.startswith(('Carrier','Door PCB','Door SW','Tact','B3FS','SMD ','Detent','FFC ','Barrel')))
shot('rest',(0,-43,8),(1,0,.05),245,lambda o:True)
# Look up from the base to show the exposed mating faces.
pivot=Matrix.Translation((0,-62.5,17.5))
for deg,label in [(82,'bevel'),(180,'heel')]:
    for o in s.objects:
        if 'flat_matrix' in o:
            v=list(o['flat_matrix'])
            o.matrix_world=pivot @ Matrix.Rotation(math.radians(-deg),4,'X') @ pivot.inverted() @ Matrix([v[i:i+4] for i in range(0,16,4)])
        if o.name.startswith('FFC '):
            for i,z in enumerate(flex.run(deg)):
                for j,x in enumerate((-5.1,5.1)):
                    o.data.vertices[2*i+j].co=(x,z.real,z.imag)
            o.data.update()
    if deg==82:
        shot('joint',(0,-62,13),(1,-.26,-.08),91,lambda o:True)
    shot(label,(0,-61,15),(.6,-1,-.63 if deg<100 else -.25),124,lambda o:True)
