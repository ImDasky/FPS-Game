"""Three-dimensional actual native captured mesh/transform/material replay on true original opaque receiver.
No billboard sprites, no invented image, no physical fire/ignition simulation. CPU source diagnostic only."""
import bpy,sys,json,hashlib,math
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
r=Path(__file__).resolve().parents[1];inp=Path(sys.argv[sys.argv.index('--')+1]).resolve();ref=json.loads((inp/'reference.json').read_text())
native_path=r/'evidence/primary-actual-native-motion.json'
if native_path.exists():native_raw=native_path.read_bytes()
else:
 index=json.loads((r/'evidence/native-motion-fragment-index.json').read_text());native_raw=b''
 for entry in index['fragments_concatenate_in_order']:
  b=(r/'evidence/native-motion-raw-fragments'/entry['file']).read_bytes()
  assert len(native_raw)==entry['offset'] and len(b)==entry['bytes'] and hashlib.sha256(b).hexdigest()==entry['sha256']
  native_raw+=b
 assert hashlib.sha256(native_raw).hexdigest()==index['canonical_raw_sha256']
native=json.loads(native_raw);native_capture_sha=hashlib.sha256(native_raw).hexdigest()
F=np.array(native['actual_imported_face_vertices'],float).reshape(-1,3,3);assert F.shape==(8,3,3)
frames=native['native_actual_frames'];assert len(frames)==120 and all(len(f['native_mesh_instances'])==14 for f in frames)
D=np.load(inp/'actual-opaque-ray-mesh.npz');tree=BVHTree.FromPolygons(D['verts'].tolist(),D['faces'].tolist(),all_triangles=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def norm(v):return v/np.linalg.norm(v,axis=-1,keepdims=True)
sc=bpy.context.scene;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=0.;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.color_depth='8'
def read(p):
 im=bpy.data.images.load(str(p),check_existing=False);W,H=im.size;a=np.empty(W*H*4,np.float32);im.pixels.foreach_get(a);v=a.reshape(H,W,4)[:,:,:3].copy();bpy.data.images.remove(im);return v
def wr(p,I):
 H,W,_=I.shape;im=bpy.data.images.new('actual native world geometry optical replay',width=W,height=H,alpha=True,float_buffer=True);px=np.concatenate([I.astype(np.float32),np.ones((H,W,1),np.float32)],axis=-1);im.pixels.foreach_set(px.ravel());im.save_render(str(p),scene=sc);bpy.data.images.remove(im)
def local_geometry(rows):
 out=[]
 for q in rows:
  T=np.asarray(q['world']);A=T[:3].T;p=T[3]
  X=F@A.T+p;out.append((X,p,np.asarray(q['linear_rgb']),float(q['opacity'])))
 return out
def render(I,cam,frame,ss=3,wrong=False):
 H,W=I.shape[:2];eye=np.array(cam['eye']);forward=norm(np.array(cam['target'])-eye);right=norm(np.cross(forward,[0,1,0]));up=norm(np.cross(right,forward));lens=cam['lens'];j=I.copy()
 a0=local_geometry(frame['native_mesh_instances']);a0.sort(key=lambda q:float((q[1]-eye)@forward),reverse=True)
 visible=0;blocked=0;pixel_count=0;total_hit_samples=0;box=[]
 for tri,origin,rgb,alpha in a0:
  if alpha<.001:continue
  delta=tri-eye;z=delta@forward
  if z.min()<.02:continue
  px=(.5+(delta@right)/z*lens/36.)*W;py=(.5+(delta@up)/z*lens/36.*W/H)*H
  x0=max(0,int(np.floor(px.min())));x1=min(W,int(np.ceil(px.max())));y0=max(0,int(np.floor(py.min())));y1=min(H,int(np.ceil(py.max())))
  if x0>=x1 or y0>=y1:continue
  box.append((x0,y0,x1,y1))
  # True exact imported native triangle intersections, not billboard projection.
  # Camera outside closed mesh: closest triangle intersection identifies visible shell once.
  E1=tri[:,1]-tri[:,0];E2=tri[:,2]-tri[:,0];T=eye-tri[:,0];q=np.cross(T,E1);got=False;cut=False
  for y in range(y0,y1):
   for x in range(x0,x1):
    X,Y=np.meshgrid(x+(np.arange(ss)+.5)/ss,y+(np.arange(ss)+.5)/ss)
    dr=norm(forward+((X.ravel()[:,None]/W-.5)*36/lens)*right+((Y.ravel()[:,None]/H-.5)*36*H/lens/W)*up)
    P=np.cross(dr[:,None,:],E2[None,:,:]);det=(P*E1[None,:,:]).sum(2);safe=np.where(abs(det)>1e-10,det,1.0)
    u=(T[None,:,:]*P).sum(2)/safe
    v=(dr[:,None,:]*q[None,:,:]).sum(2)/safe
    dist=(E2*q).sum(1)[None,:]/safe
    valid=(abs(det)>1e-10)&(u>=0)&(v>=0)&(u+v<=1)&(dist>0)
    front=np.min(np.where(valid,dist,np.inf),axis=1);hit_count=0
    for k,t in enumerate(front):
     if not np.isfinite(t):continue
     total_hit_samples+=1;h=tree.ray_cast(Vector(eye),Vector(dr[k]),140.)[3]
     if not wrong and h is not None and h<t:cut=True;continue
     hit_count+=1
    if hit_count:
     w=alpha*hit_count/(ss*ss);j[y,x]=j[y,x]*(1-w)+rgb*w;got=True;pixel_count+=1
  if got:visible+=1
  if cut:blocked+=1
 box0=[min(k[0]for k in box),min(k[1]for k in box),max(k[2]for k in box),max(k[3]for k in box)] if box else [0,0,0,0]
 return j,{'phase':frame['phase'],'native_source_active_visible_meshes':visible,'source_occluded_meshes':blocked,'actual_covered_pixel_samples':pixel_count,'actual_ray_mesh_hits':total_hit_samples,'roi_bottom_origin':box0}
for n in ['street','side']:
 cam=ref['cameras'][n];src=inp/(n+'.exr');assert sha(src)==cam['exr_sha256'];I=read(src);measure=[]
 for i in range(0,120,5):
  _,q=render(I,cam,frames[i],3);measure.append((i,q))
 # Most visible actual source frame, identical original geometry and camera per variant.
 i,chosen=max(measure,key=lambda q:q[1]['native_source_active_visible_meshes']);A,actual=render(I,cam,frames[i],5);B,wrong=render(I,cam,frames[i],5,True)
 for tag,j in [('clear',I),('elmwick',A),('no-depth-negative',B)]:wr(r/'previews'/(n+'-'+tag+'.png'),j)
 d={'source_native_motion_sha256':native_capture_sha,'receiver_opaque_mesh_sha256':sha(inp/'actual-opaque-ray-mesh.npz'),'actual_source_frame_sha256':cam['exr_sha256'],'camera':cam,'source_mode':'Actual original native captured rotated closed mesh triangles and per-instance color/opacity, actual original source geometry + CPU source radiance. CPU super-sampled ray hits, not native shader pixels. No equipment or real ignition behavior.','selected_frame':i,'actual':actual,'wrong_no_depth':wrong,'sampled_phases':[q for _,q in measure]}
 (r/'evidence'/(n+'-actual-optics.json')).write_text(json.dumps(d,indent=2)+'\n');print(n,actual,'wrong',wrong,flush=True)
 out=r/'previews'/(n+'-frames');out.mkdir(exist_ok=True)
 for i in range(120):
  J,_=render(I,cam,frames[i],3);wr(out/(f'{i:03}.png'),J)
