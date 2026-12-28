# Render from the saved open pose. Run with Blender 5.3 in background mode.
import bpy as b, sys, math
from mathutils import Matrix, Vector
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import datum
datum.restore()
root=Path(__file__).resolve().parents[1]
import flex
s=b.context.scene
cam=s.camera
out=root/'build/frames-depth'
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
def ramp_clock(clock,start):return ease((clock-start)/1.55)
def stage(o):
    n=o.name
    x,y,z=objects[o].translation
    if n=='Housing':return 0
    if n=='Door back' or n.startswith('Rear screw'):return 0
    if n.startswith(('Protected','Pack','MAX17048','JST','Battery','SPST','FPC antenna')):return 1
    if n.startswith(('SMD ','J10 tail','Carrier','Door PCB','Door SW','Tact','PCF','XIAO','USB C','B3F','ICM20948','IMU isolator','M2.5 board')):return 2
    if n.startswith(('Barrel',)):return 5
    if n.startswith(('Fascia','Flip shield','Inlay','Drive','M2.5','Closure','Detent door','M1 ')) or o.type=='FONT':return 4
    if n.startswith('Detent body'):return 0
    return 3
# Optional inclusive first and last frame for a partial rerender.
limits=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
first,last=map(int,limits) if limits else (0,383)
for frame in range(first,last+1):
    clock=frame/12
    close=ease((clock-3.9)/1.7)-ease((clock-16.25)/1.7)
    t=clock-min(14,max(0,clock-4))
    path=out/f'{frame:04}.png'
    if path.exists() and path.stat().st_mtime > max(Path(__file__).stat().st_mtime,Path(b.data.filepath).stat().st_mtime):continue
    def ramp(a,d):return ease((t-a)/d)
    angle=16+round(164*(ramp(10.6,2.4)-ramp(14.0,2.5)))
    motion=pivot @ Matrix.Rotation(math.radians(-angle),4,'X') @ pivot.inverted()
    for o,base in objects.items():
        x,y,z=base.translation
        door='flat_matrix' in o
        phase=stage(o)
        o.hide_render=False
        offset=Vector((0,0,0))
        name=o.name
        # Keep the camera and its flexible tail together as one subassembly.
        if name.startswith(('ICM20948','IMU isolator','J4 wire','IMU detail')):
            o.hide_render=t<3.4
            offset.z=32*(1-ramp(3.4,.6))
        elif name.startswith(('Camera screw','Radar screw','ToF screw')):
            o.hide_render=clock<16.15
            offset.y=-15*(1-ease((clock-16.15)/.9))
        elif name.startswith(('Radar insert','ToF insert','Camera insert')):
            o.hide_render=clock<14.6
            offset.y=-10*(1-ease((clock-14.6)/.6))
        elif ' keeper' in name:
            o.hide_render=clock<15.2
            offset.y=-18*(1-ease((clock-15.2)/.95))
        elif name.startswith(('J12 wire','J13 wire','J12 plug','J13 plug','J12 stripe','J13 stripe')):
            o.hide_render=clock<16.3
        elif name.startswith(('J12 pad','J13 pad','J12 socket','J13 socket')):
            o.hide_render=t<2.2
            offset.z=130*(1-ramp(2.2,1.75))
        elif name.startswith(('Sense ', 'Camera FPC','OV camera','Camera lens','Optical glass',
                            'Lens pupil','FPC route','Radar ','J12 ','ToF ','Lens gasket')):
            if name.startswith(('Sense ', 'Camera FPC')): start=5.45
            elif name.startswith(('OV camera','Camera lens','Optical glass','Lens pupil','FPC route')):start=7.7
            elif name.startswith(('Radar ','J12 ')):start=10.45
            elif name.startswith('ToF '):start=12.85
            else:start=14.6
            o.hide_render=clock<start
            left=1-ramp_clock(clock,start)
            if start==14.6:offset.y=47*left
            else:offset.z=42*left
        elif o.name.startswith('FFC'):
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
    # Orbit over the USB edge, looking back at the optical faces.
    target=target.lerp(Vector((0,51,18)),close)
    az=az*(1-close)+math.radians(137+61*ease((clock-6)/10))*close
    el=el*(1-close)+math.radians(42-23*ease((clock-7)/8))*close
    cam.location=target+Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)))*520
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=320-32*ramp(0,9)+24*math.sin(a)-36*(1-math.cos(a))/2+85*ramp(15.2,2.4)
    cam.data.ortho_scale=cam.data.ortho_scale*(1-close)+(79+28*ease((clock-8)/3))*close
    s.render.filepath=str(path)
    b.ops.render.render(write_still=True)
