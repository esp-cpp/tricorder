"""Isolate the matching Sense and camera stack for the movie cutaway."""
import bpy as b
from pathlib import Path
from math import sin, cos, radians
from mathutils import Vector

scene=b.context.scene
cam=scene.camera
folder=Path(__file__).resolve().parents[1]/'build/frames-depth'
folder.mkdir(parents=True,exist_ok=True)
for o in scene.objects:
    if o.type in ('MESH','FONT'):
        o.hide_render=not o.name.startswith(('Sense ', 'XIAO', 'USB C', 'Camera FPC',
            'OV camera', 'Camera lens', 'Optical glass', 'Lens pupil', 'FPC route'))
scene.render.resolution_x,scene.render.resolution_y=1024,576
scene.render.resolution_percentage=100
scene.cycles.samples=4
scene.cycles.max_bounces=3
scene.render.use_persistent_data=True
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'
scene.render.film_transparent=True
target=Vector((4,54,15))
for i in range(36):
    a=radians(43+83*i/35)
    cam.location=target+Vector((sin(a),-cos(a),.39))*180
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=64
    scene.render.filepath=str(folder/f'flex{i:02}.png')
    b.ops.render.render(write_still=True)
