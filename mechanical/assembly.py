# Render from the saved open pose. Run with Blender 5.3 in background mode.
import bpy as b, sys, math
from mathutils import Matrix, Vector
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'mechanical'))
import flex
s=b.context.scene
cam=s.camera
out=root/'build/frames'
out.mkdir(parents=True,exist_ok=True)
s.render.resolution_x,s.render.resolution_y=1024,576
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGBA'
s.render.use_persistent_data=True
s.cycles.samples=2
s.cycles.max_bounces=2
s.cycles.use_denoising=True
s.cycles.use_adaptive_sampling=False
s.render.film_transparent=True
pivot=Matrix.Translation((0,-62.5,17.5))
objects={o:o.matrix_world.copy() for o in s.objects if o.type in ('FONT','MESH')}
def ease(t):
    u=min(1,max(0,t))
    return u*u*(3-2*u)
def stage(o):
    n=o.name
    x,y,z=objects[o].translation
    if n=='Housing':return 0
    if n=='Door back' or n.startswith('Rear screw'):return 0
    if n.startswith(('Protected','Pack','MAX17048','JST','Battery','SPST','FPC antenna')):return 1
    if n.startswith(('Carrier','Door PCB','Door SW','Tact','PCF','XIAO','USB C','B3F','M2.5 board')):return 2
    if n.startswith(('Barrel',)):return 5
    if n.startswith(('Fascia','Flip shield','Inlay','Drive','M2.5','Closure','Detent door','M1 ')) or o.type=='FONT':return 4
    if n.startswith('Detent body'):return 0
    return 3
for frame in range(216):
    t=frame/12
    path=out/f'{frame:04}.png'
    if path.exists():continue
    def ramp(a,d):return ease((t-a)/d)
    angle=round(180*(ramp(10.6,2.4)-ramp(14.0,2.5)))
    motion=pivot @ Matrix.Rotation(math.radians(-angle),4,'X') @ pivot.inverted()
    for o,base in objects.items():
        x,y,z=base.translation
        door=o.name=='Flip shield' or y < -66
        phase=stage(o)
        o.hide_render=False
        offset=Vector((0,0,0))
        if o.name.startswith('FFC'):
            o.hide_render=t<4.7
            for i,p in enumerate(flex.run(angle)):
                for j,xx in enumerate((-5.1,5.1)):o.data.vertices[i*2+j].co=(xx,p.real,p.imag)
            o.data.update()
        elif phase==5:
            o.hide_render=t<7.6
            offset.x=math.copysign(38,x)*(1-ramp(7.6,1.55))
        elif phase:
            start=[0,.35,2.2,4.05,6.05][phase]
            o.hide_render=t<start
            offset.z=(130 if phase!=4 else 155)*(1-ramp(start,1.75))
        o.matrix_world=Matrix.Translation(offset) @ (motion @ base if door else base)
    # Track the center of the sweep, then pull in for the shut case.
    a=math.radians(angle)
    target=Vector((0,-43+46*(1-math.cos(a))/2,10+33*math.sin(a)+10*(1-ramp(7,2))))
    az=math.radians(62+16*ramp(0,10)-43*ramp(13,5))
    el=math.radians(32+10*ramp(0,9)-23*ramp(9,2)+28*ramp(12,2)-24*ramp(14,2)+31*ramp(16,2))
    cam.location=target+Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)))*520
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=320-32*ramp(0,9)+24*math.sin(a)-36*(1-math.cos(a))/2+85*ramp(15.2,2.4)
    s.render.filepath=str(path)
    b.ops.render.render(write_still=True)
