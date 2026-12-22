"""Read evaluated world meshes from the saved file, never the generation session."""
import bpy,numpy as np,hashlib,sys
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parents[1]))
from kit.layout import read,save,check,key
s=bpy.context.scene
layout=read(P/'data'/(s['layout']+'.json'));proxy=next(c for c in s.collection.children if 'Collision proxies' in c.name)
proxy.hide_viewport=False;bpy.context.view_layer.update()
g=bpy.context.evaluated_depsgraph_get()
def points(name):
    ob=s.objects[name].evaluated_get(g);m=np.array(ob.matrix_world)
    a=np.empty(len(ob.data.vertices)*3,'f');ob.data.vertices.foreach_get('co',a)
    return (a.reshape(-1,3).astype('d')@m[:3,:3].T+m[:3,3])*1000
def bounds(name):
    a=points(name);return np.round([a.min(axis=0),a.max(axis=0)],4).tolist()
def digest(path):
    with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
rec=dict(layout=layout['layout'],layout_key=key(layout),engine=bpy.app.version_string,source=digest(bpy.data.filepath),
    packed=sum(1 for i in bpy.data.images if i.packed_file),faces=sum(len(o.data.polygons) for o in s.objects if o.type=='MESH'),
    seams=[],panels={},gates={},portals={})
last=None
for p in layout['rows']:
    k=p['id'];first=None;last_name=None
    mat=np.array(s.objects[k].matrix_world)
    check(np.linalg.det(mat[:3,:3])>.9999,'Left-handed root')
    m=dict(root=np.round(mat,6).tolist(),sha=s.objects[k]['stock'],pieces=[])
    for i,reg in enumerate(p['regions']):
        n=k+'.skin.'+str(i);w=s.objects[n]['width_samples'];a=points(n).reshape(-1,w,3)
        if i==0:first=a[:,0,:]
        if i==(0 if p['kind']=='return' else 2):end=a[:,-1,:]
        m['pieces'].append(dict(shape=list(a.shape[:2]),bounds=np.round([a.min(axis=(0,1)),a.max(axis=(0,1))],4).tolist()))
    if last is not None:
        err=np.linalg.norm(first-last,axis=-1)
        rec['seams'].append(dict(pair=[previous,k],pairs=len(err),peak_mm=float(err.max()),height_mm=float(first[-1,2]-first[0,2])))
    previous=k;last=end
    m['pipe']=bounds(k+'.Downspout');rec['panels'][k]=m
    if p['kind']=='gate':
        rec['gates'][k]={n:bounds(k+'.'+n) for n in ['L.core','R.core','H.core','threshold','sill','Collision.infill.0','Collision.infill.1','Collision.infill.2']}
proxy.hide_viewport=True;bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
def ray(a,b):
    u=Vector(a)*.001;delta=Vector(b)*.001-u
    yes,pt,no,i,o,ma=s.ray_cast(g,u,delta.normalized(),distance=delta.length)
    return [o.name,[round(v*1000,4) for v in pt]] if yes else None
for p in layout['rows']:
    if p['kind']!='gate':continue
    k=p['id'];X=p['start'][0];L,_,R,H=p['clear'];L+=X;R+=X;D=p['depth'];r=[]
    for x in (L-7,L-1,L+1,L+7,L+45,(L+R)//2,R-45,R-7,R-1,R+1,R+7):
        for z in (9,179,787,1490,2090,H-2,H+2,H+50):
            for offset in (-46,0,46):
                u=[x,-60,z];v=[x+offset,D+60,z]
                for a,b in [(u,v),(v,u)]:r.append([a,b,ray(a,b)])
    cap=[]
    for x in np.linspace(L+40,R-40,1+int(np.ceil((R-L-80)/240))):
        cap.append(ray((x,45,25),(x,45,-16)))
    rec['portals'][k]=dict(rays=r,screws=cap)
dest=Path(sys.argv[-1]);save(dest,rec)
print('World readback',rec['layout'],rec['seams'],rec['packed'])
