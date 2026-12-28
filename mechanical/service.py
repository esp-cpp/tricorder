"""Run on the open assembly. Service the removed fascia on the bench."""
import bpy as b
from pathlib import Path
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
def mesh(o,d=0):
    m=Matrix.Translation((0,-d,0)) @ o.matrix_world
    return BVHTree.FromPolygons([m@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
s=b.context.scene
fixed=[o for o in s.objects if o.type=='MESH' and o.name.startswith((
    'Fascia','Radar ','Camera ','ToF ','OV camera','Lens ','Optical glass',
    'J12 AT','J12 solder')) and 'FPC' not in o.name]
trees={o:mesh(o) for o in fixed}
def clear(m,exclude):
    hits=[o.name for o,t in trees.items() if o not in exclude and m.overlap(t)]
    assert not hits,hits
for key,parts in [('Radar',('Radar rear','J12 AT','J12 solder')),
                  ('Camera',('OV camera','Camera lens','Lens pupil','Optical glass')),
                  ('ToF',('ToF 3417','ToF optical','ToF solder','ToF VL'))]:
    keeper=s.objects[key+' keeper']
    screws=[o for o in fixed if o.name.startswith(key+' screw')]
    modules=[o for o in fixed if o.name.startswith(parts)]
    assert len(screws)==2 and modules
    for screw in screws:
        x,y,z=screw.location
        y0=min((screw.matrix_world@v.co).y for v in screw.data.vertices)
        b.ops.mesh.primitive_cylinder_add(vertices=48,radius=1.65,depth=18,
            location=(x,y0-9.2,z),rotation=(1.57079633,0,0))
        tool=b.context.object
        print(key,'driver',x,z)
        clear(mesh(tool),[screw])
        b.data.objects.remove(tool,do_unlink=True)
        for n in range(1,25):
            clear(mesh(screw,n*.25),[screw])
    for n in range(1,49):
        clear(mesh(keeper,n*.25),[keeper,*screws])
        for module in modules:
            clear(mesh(module,n*.25),[keeper,*screws,*modules])
    print(key,'service path passed')

# Repeat the withdrawal trial with the actual sliced-part inputs. The STL
# files share assembly coordinates so no best-fit alignment is needed.
root=Path(__file__).resolve().parent
def load_part(folder,name):
    b.ops.wm.stl_import(filepath=str(root/folder/(name+'.stl')))
    return b.context.object
crown=load_part('fit','Crown Fascia')
trials=[(load_part('print',key+' keeper'),load_part('fit',key+' blank'))
        for key in ('Radar','Camera','ToF')]
trees={o:mesh(o) for o in [crown]+[o for pair in trials for o in pair]}
for plate,blank in trials:
    clear(mesh(blank),[blank])
    for n in range(49):
        clear(mesh(plate,n*.25),[plate])
        clear(mesh(blank,n*.25),[plate,blank])
    print(blank.name,'STL fit and removal passed')
