"""Check the actual trial meshes in the saved open assembly."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import datum
datum.restore()
import bpy as b
from mathutils import Matrix
from mathutils.bvhtree import BVHTree

root=Path(__file__).parent
import flex

def tree(o):
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],
                                [p.vertices[:] for p in o.data.polygons])

def load(name):
    b.ops.wm.stl_import(filepath=str(root/'draft'/(name+' mock.stl')))
    o=b.context.object
    if name=='OLED':
        # The printed gauge is flat with its center two mm above the bed.
        o.matrix_world=b.data.objects['OLED'].matrix_world @ Matrix.Translation((0,0,-2))
    # Probe fit beyond nominal face contact.
    for case in ('Housing','Fascia','Flip shield','Door back'):
        ob=b.data.objects[case]
        t=BVHTree.FromPolygons([ob.matrix_world@(v.co-.035*v.normal) for v in ob.data.vertices],
                            [p.vertices[:] for p in ob.data.polygons])
        assert not tree(o).overlap(t),(name,case)
    return tree(o)

parts={name:load(name) for name in 'Main Door Cell Gauge TFT OLED Speaker Switch Humidity Light Motion Amplifier'.split()}
check=('QT lead','Key ','Door key','FFC route','FPC route','J12 wire','J13 wire','Audio cradle','Radar ',
       'Camera keeper','Camera screw','ToF ','OV camera','Hall pin','U5 DRV','LED','Diffuser','FPC antenna')
for o in b.context.scene.objects:
    if o.type=='MESH' and o.name.startswith(check):
        t=tree(o)
        if o.name.startswith('QT lead'):
            # Exclude the two intentional wire-to-plug interfaces only.
            verts=[o.matrix_world @ v.co for v in o.data.vertices]
            faces=[p.vertices[:] for p in o.data.polygons
                   if all(verts[i].x > (19.40 if verts[i].z < 5 else 10.56) for i in p.vertices)]
            t=BVHTree.FromPolygons(verts,faces)
        for name,p in parts.items():
            assert not p.overlap(t),(name,o.name)
for name,p in parts.items():
    for other,q in parts.items():
        if name<other:assert not p.overlap(q),(name,other)
# The production bridge bears on the front of the PCB and the module underside.
b.ops.wm.stl_import(filepath=str(root/'print'/'IMU bridge.stl'))
bridge=b.context.object
v=[bridge.matrix_world @ pt.co for pt in bridge.data.vertices]
for pt in v:
    pt.z=3.8+(pt.z-3.8)*.99
seat=BVHTree.FromPolygons(v,[p.vertices[:] for p in bridge.data.polygons])
for name,p in parts.items():
    assert not seat.overlap(p),('IMU bridge',name)
# Trim only the two termination points at which the ribbon touches copper.
fixed=[(o.name,tree(o)) for o in b.context.scene.objects
       if o.type=='MESH' and o.name.startswith(('LED','Diffuser')) and o.location.y>-60]
for angle in range(16,181):
    path=flex.run(angle)[1:-1]
    for name in ('Main','Door'):
        local=path if name=='Main' else [flex.turn(z,-angle) for z in path]
        verts=[(x,z.real,z.imag) for z in local for x in (-5.1,5.1)]
        strip=BVHTree.FromPolygons(verts,[(i,i+1,i+3,i+2) for i in range(0,len(verts)-2,2)],epsilon=.075)
        assert not parts[name].overlap(strip),(name,angle)
        if name=='Main':
            for ref,t in fixed:
                assert not t.overlap(strip),(ref,angle)
print('Passed dry assembly envelopes, sensor looms and 165 flex poses')
