"""Run against Tricorder.blend to create an independent forward sensor fit study."""
import bpy as b, bmesh, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path

root=Path(__file__).resolve().parents[1]
s=b.context.scene
def apply(o,mod):
    b.ops.object.select_all(action='DESELECT')
    b.context.view_layer.objects.active=o
    o.select_set(True)
    b.ops.object.modifier_apply(modifier=mod.name)
def part(name,xyz,dims,material,bevel=0):
    if len(dims)==3:
        b.ops.mesh.primitive_cube_add(size=1,location=xyz)
        o=b.context.object
        o.dimensions=dims
    else:
        b.ops.mesh.primitive_cylinder_add(vertices=80,radius=dims[0],depth=dims[1],
                                         rotation=(math.pi/2,0,0),location=xyz)
        o=b.context.object
    o.name=name
    o.data.materials.append(b.data.materials[material])
    b.ops.object.transform_apply(location=False,rotation=True,scale=True)
    if bevel:
        mod=o.modifiers.new('Edge','BEVEL')
        mod.width=bevel
        mod.segments=4
        apply(o,mod)
    return o

case=part('Sensor head trial',(0,74.3,22.8),(72,14,19),'Elastomer',1.9)
def cut(xyz,dims,r=0):
    tool=part('Opening',xyz,dims,'Midnight',r)
    mod=case.modifiers.new('Pocket','BOOLEAN')
    mod.operation='DIFFERENCE'
    mod.solver='EXACT'
    mod.object=tool
    apply(case,mod)
    b.data.objects.remove(tool,do_unlink=True)

# Open rear. Two bays separated by a solid web. Sensor faces both point along +Y.
cut((-22,72.5,22.8),(22.4,13.8,15.4),.65)
cut((12,72.5,22.8),(42,13.8,14.8),.65)
cut((-22,80,22.8),(6.35,6))
# Cable exits on the underside, laterally clear of the USB opening.
cut((-22,68.6,15),(15,5,6),.35)
cut((14,68.6,15),(6,5,6),.35)
study=[part('Camera envelope only',(-22,71.6,22.8),(14,2,14),'PCB',.35),
       part('Optics envelope',(-22,76.65,22.8),(5.65,8),'Midnight',.25),
       part('Front element',(-22,80.9,22.8),(4.7,.45),'Glass',.19),
       part('Entrance pupil',(-22,81.14,22.8),(2.55,.13),'Elastomer',.05),
       part('MS58 board allowance',(12,72.9,22.8),(39,1.6,9),'PCB',.2),
       part('Rear component allowance',(12,70.6,22.8),(34,2.8,8),'Elastomer',.2)]
# Graphic treatment on the nonmetallic window, no metallic paint or foil.
for x in (-13,-11):
    part('Index',(x,81.36,22.8),(1,.09,8),'Apricot')
part('Radar window',(12,81.36,22.8),(42,.09,12),'Midnight')
for i in range(5):
    part('Index',(4+4*i,81.45,22.8),(2,.06,2+min(i,4-i)*2),'Transfer ivory')

b.context.view_layer.update()
def tree(o):
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],
                               [p.vertices[:] for p in o.data.polygons])
bounds=tree(case)
for obj in study+[b.data.objects[n] for n in ('USB C','Fascia','Housing','Flip shield')]:
    assert not bounds.overlap(tree(obj)),obj.name
assert 79.4-(72.9+.8)>=5
bm=bmesh.new()
bm.from_mesh(case.data)
assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
bm.free()
b.ops.object.select_all(action='DESELECT')
case.select_set(True)
b.context.view_layer.objects.active=case
b.ops.wm.stl_export(filepath=str(root/'mechanical/Sensor head trial.stl'),export_selected_objects=True)
cam=s.camera
cam.location=(107,258,164)
cam.rotation_euler=(Vector((0,44,12))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.ortho_scale=141
s.render.resolution_x,s.render.resolution_y=1152,810
s.render.filepath=str(root/'renders/head.png')
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(root/'mechanical/Sensor head study.blend'),compress=True)
b.ops.render.render(write_still=True)
