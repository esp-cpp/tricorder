"""Crop the production geometry for hinge, catch and sensor trials."""
import bpy as b
from pathlib import Path
folder=Path(__file__).resolve().parent/'fit'
folder.mkdir(exist_ok=True)
for name,lo,hi in [
    ('Fascia',(-41,52,10),(41,69,35)),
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
