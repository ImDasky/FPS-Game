"""Test the evaluated window assembly in world space after reopening the saved source."""
import bpy,sys,hashlib,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
s=bpy.context.scene
deps=bpy.context.evaluated_depsgraph_get()
vertices=[];faces=[];names=[]
for obj in s.objects:
    if obj.type!='MESH' or obj.hide_render or not any(c.name.startswith('Window /') for c in obj.users_collection):continue
    o=obj.evaluated_get(deps);data=o.data;k=len(vertices)
    vertices.extend(tuple(o.matrix_world@v.co*1000) for v in data.vertices)
    faces.extend([k+b for b in p.vertices] for p in data.polygons)
    names.extend([o.name]*len(data.polygons))
tree=BVHTree.FromPolygons(vertices,faces,all_triangles=False)
tests=[]
def check(group,x,z,kind,low,high):
    pos,n,idx,d=tree.ray_cast(Vector((x,-400,z)),Vector((0,1,0)),2000)
    name=names[idx] if idx is not None else 'MISS'
    y=round(float(pos.y),3) if pos is not None else None
    tests.append(dict(group=group,x_mm=x,z_mm=z,expected=kind,limits_mm=[low,high],hit=name,y_mm=y,ok=bool(name.startswith(kind) and y is not None and low<=y<=high)))
for i in range(8):
    for j in range(4):
        x=837.5+275*i;z=1275+350*j
        check('pane',x,z,'Dispatch pane',40.75,40.85)
        for dz in (-157,157):check('putty',x,z+dz,'Glazing / knifed putty',26,41)
    # This threshold is lapped intentionally. Verify both the apron and the exposed upper return.
    check('base lap',837.5+275*i,1100,'Profile / shoe',-56.1,-55.9)
    check('rail',837.5+275*i,1112,'Profile / rail0',-.5,2)
    for j in range(1,5):check('rail',837.5+275*i,1100+350*j,'Profile / rail'+str(j),-6,2)
for x in (702,2898):
    for z in (1170,1519,2087,2430):
        check('outboard seat',x,z,'Slot bed',-7,-6)
        for d in [-3,3]:
            check('outboard face',x+d,z,('Slotted screw','Slot bed'),-8,-6)
for i in range(9):check('upright',700+275*i,1811,'Profile / post'+str(i),-12,3)
for x in (644,2956):
    check('jamb',x,1760,'Profile / jamb',-28.05,-27.95)
    for z in (1199,1587,2007,2401):check('fastener',x,z,'Slot bed',-32,-31)
for x in [731,1054,1522,2078,2546,2869]:
    check('drain slot',x,1085,'Weep cavity',-39,-37)
    check('drain lip',x,1091,'Weep hood',-65,-54)
for x in (845,1380,1800,2320,2714):
    check('cast face',x,1026,'Profile / sill',-168,-148)
for h in range(4):
    x=1820+2780*h-1260
    for i in range(9):
        for j in range(3):check('roof glass',x+(i+.5)*280,3725+(j+.5)*766/3,'Upper pane',1254.95,1255.05)
    for i in range(10):check('roof post',x+i*280,4070,'Profile / tower',1209,1213)
with open(bpy.data.filepath,'rb') as f:scene=hashlib.file_digest(f,'sha256').hexdigest()
fails=[t for t in tests if not t['ok']]
out=dict(scene=scene,tests=tests)
Path(sys.argv[-1]).write_text(json.dumps(out,indent=1))
print(len(tests),'probe hits,',len(fails),'exceptions',fails[:5])
if fails:raise ValueError('Probe miss. Inspect the record')
