"""Crop the production geometry for hinge, catch and sensor trials."""
import bpy as b
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import datum
datum.restore()
folder=Path(__file__).resolve().parent/'fit'
folder.mkdir(exist_ok=True)
for name,lo,hi in [
    ('Fascia',(-41,51,10),(41,69,35)),
    ('Housing',(10,-69,.25),(45,-38,22)),
    ('Fascia',(10,-69,0),(45,-37,24)),
    ('Flip shield',(10,-89,-2),(45,-58,25)),
    ('Door back',(10,-89,-2),(45,-58,25)),
    ('Fascia', (28,-20,0),(40,-6,20)),
    ('Flip shield',(29,-115,12),(39,-106,21)),
]:
    o=b.data.objects[name].copy()
    o.data=o.data.copy()
    b.context.scene.collection.objects.link(o)
    b.ops.mesh.primitive_cube_add(size=1,location=[(x+y)/2 for x,y in zip(lo,hi)])
    c=b.context.object
    c.dimensions=[y-x for x,y in zip(lo,hi)]
    b.ops.object.transform_apply(location=False,rotation=False,scale=True)
    b.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    b.context.view_layer.objects.active=o
    mod=o.modifiers.new('Section','BOOLEAN')
    mod.object=c
    mod.solver='EXACT'
    mod.operation='INTERSECT'
    b.ops.object.modifier_apply(modifier=mod.name)
    part=('Right ' if lo[0]==10 else 'Crown ' if lo[0]<0 else 'Hall ')+name
    b.ops.wm.stl_export(filepath=str(folder/(part+'.stl')),export_selected_objects=True)


# Depth gauges for the three pockets. Sensor envelopes only, no flex or leads.
def save_trial(o,name):
    b.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    b.context.view_layer.objects.active=o
    b.ops.wm.stl_export(filepath=str(folder/(name+'.stl')),export_selected_objects=True)

for key,board,parts in [
    ('Radar','J12 AT581X antenna',['Radar rear parts']),
    ('Camera','OV camera flex end',['Camera lens']),
    ('ToF','ToF 3417',['ToF VL53L5CX'])]:
    base=b.data.objects[board].copy()
    base.data=base.data.copy()
    b.context.scene.collection.objects.link(base)
    for name in parts:
        obj=b.data.objects[name].copy()
        obj.data=obj.data.copy()
        b.context.scene.collection.objects.link(obj)
        # Overlap the PCB for a watertight union, preserving the free face.
        d=.3 if key=='Radar' else -.15
        obj.location.y+=d/2
        obj.dimensions.y+=abs(d)
        if key!='Camera':
            # Square off tiny component fillets for a conservative FDM gauge.
            obj.hide_render=True
            b.ops.mesh.primitive_cube_add(size=1,location=obj.location)
            b.context.object.dimensions=obj.dimensions
            obj=b.context.object
            b.ops.object.transform_apply(location=False,rotation=False,scale=True)
        b.context.view_layer.objects.active=base
        mod=base.modifiers.new('Envelope','BOOLEAN')
        mod.object=obj
        mod.solver='EXACT'
        mod.operation='UNION'
        b.ops.object.modifier_apply(modifier=mod.name)
    save_trial(base,key+' blank')

# A cropped production boss for insert installation practice.
boss=b.data.objects['Fascia'].copy()
boss.data=boss.data.copy()
b.context.scene.collection.objects.link(boss)
b.ops.mesh.primitive_cube_add(size=1,location=(-34.7,61.5,27.3))
tool=b.context.object
tool.dimensions=(7,13,6)
b.ops.object.transform_apply(location=False,rotation=False,scale=True)
b.context.view_layer.objects.active=boss
mod=boss.modifiers.new('Insert trial','BOOLEAN')
mod.object=tool
mod.operation='INTERSECT'
mod.solver='EXACT'
b.ops.object.modifier_apply(modifier=mod.name)
save_trial(boss,'Insert trial')
