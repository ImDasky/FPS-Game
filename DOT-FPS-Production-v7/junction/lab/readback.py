"""Run in Blender after reopening the packed deliverable. Read actual evaluated vertices and shot segments."""
import bpy,sys,json,hashlib
from pathlib import Path
import numpy as np
from mathutils import Vector
out=Path(sys.argv[-1]);P=Path(__file__).resolve().parent
s=bpy.context.scene;proxy=next(c for c in s.collection.children if 'Collision proxies' in c.name)
proxy.hide_viewport=False;bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
m=json.loads((P/'data/model.json').read_text())
L,R,H=m['clear'];W,D,Z=m['extent'];ids={j['id'] for j in m['parts']+m['colliders']}
for j in m['studs']:ids.update(j['id']+'.'+k for k in ['washer','hex','dimple'])
ids.add('sill')
for o in s.objects:
    if o.name.startswith('Tread.'):ids.add(o.name)
bounds={};surfaces={}
for key in sorted(ids|{'Masonry.'+k for k in ['west','east','turn','head']}):
    o=s.objects[key]
    # The hidden proxies are plain boxes. Their visibility in the art scene is intentionally off.
    obj=o.evaluated_get(g)
    a=np.empty(len(obj.data.vertices)*3,dtype='f')
    obj.data.vertices.foreach_get('co',a);a=a.reshape(-1,3).astype('d')
    M=np.asarray(obj.matrix_world);v=(a@M[:3,:3].T+M[:3,3])*1000
    bounds[key]=[v.min(axis=0).round(5).tolist(),v.max(axis=0).round(5).tolist()]
    if key.startswith('Masonry.'):
        shape=np.load(P/'data'/(key.split('.')[1]+'.npy'),mmap_mode='r').shape
        surfaces[key.split('.')[1]]=v.reshape(*shape,3)
a,b,c,d=[surfaces[k] for k in ('west','head','east','turn')]
def distance(x,y):return float(np.linalg.norm(x-y,axis=-1).max())
errors=[distance(a[625:,-1],b[:,0]),distance(b[:,-1],c[625:,0]),distance(c[:,-1],d[:,0])]
proxy.hide_viewport=True;bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
# Finite portal-only segments from both sides. Ignore geometry deep in the room.
def ray(origin,target):
    u=Vector(origin)*.001;r=Vector(target)*.001-u
    hit,point,normal,index,obj,matrix=s.ray_cast(g,u,r.normalized(),distance=r.length)
    return [obj.name,[round(a*1000,5) for a in point]] if hit else None
probes=[]
for x in (L-7,L-1,L+1,L+7,L+45,(L+R)//2,R-45,R-7,R-1,R+1,R+7):
    for z in (9,179,787,1490,2090,H-2,H+2,H+50):
        for dx in (-46,0,46):
            start=[x,-60,z];end=[x+dx,280,z]
            for a1,b1 in [(start,end),(end,start)]:
                probes.append(dict(a=a1,b=b1,first=ray(a1,b1)))
def down(x,y):return ray((x,y,240),(x,y,-72))
sill={str(y):down(2400,y) for y in [-230,-129,-115,-84,-36,-12,10,110,203]}
ports={str(t['id']):ray([*t['xyz'][:2],t['xyz'][2]-4],[*t['xyz'][:2],-60]) for t in m['sockets']}
screws=[down(1440+j*240,45) for j in range(9)]
base={str(x):ray((x,-68,-8),(x,177,-8)) for x in [1210,1360,3440,3510]}
def digest(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
result=dict(source=digest(bpy.data.filepath),construction=digest(P/'data/model.json'),blender=bpy.app.version_string,
    packed_images=sum(1 for im in bpy.data.images if im.packed_file),faces=sum(len(obj.data.polygons) for obj in s.objects if obj.type=='MESH'),
    bounds=bounds,edge_errors_mm=errors,probes=probes,sill=sill,ports=ports,base=base,screws=screws)
out.write_text(json.dumps(result,indent=1)+'\n')
print(result['packed_images'],result['faces'],errors,ports,sill,base)
