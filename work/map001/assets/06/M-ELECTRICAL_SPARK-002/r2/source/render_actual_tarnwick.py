"""Actual native triangle and alpha source replay using existing original matched CPU cameras.
Outputs sparse premultiplied linear-color samples, integrated over subpixels.
Not native GPU, real-world process, live lighting or game performance.
"""
from pathlib import Path
import sys,hashlib,json,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
r=Path(__file__).resolve().parents[1];inp=Path(sys.argv[sys.argv.index('--')+1]);out=Path(sys.argv[sys.argv.index('--')+2]);out.mkdir(exist_ok=True,parents=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
stock=json.loads((inp/'source-manifest.json').read_text());xyz=[]
for a in stock['files']:
 p=inp/(a['name']+'.xyz');assert sha(p)==a['raw_native_transformed_triangles_sha256'];xyz.append(np.fromfile(p,dtype='<f4').reshape(-1,3))
V=np.concatenate(xyz,axis=0);verts,inv=np.unique(V,axis=0,return_inverse=True);tree=BVHTree.FromPolygons(verts.tolist(),inv.reshape(-1,3).tolist(),all_triangles=True)
raw=r/'tests/native-motion-primary.json';native=json.loads(raw.read_text());F=[np.asarray(a).reshape(-1,3,3)for a in native['actual_native_closed_face_vertices_by_role']];assert [len(a)for a in F]==[16,12];U=[np.asarray(a).reshape(-1,3,2)for a in native['actual_native_face_uv_by_role']];frames=native['actual_native_motion_frames'];assert len(frames)==48
# Original renderer authored source Blender eye/target mapped from (x,-z,y) to native Godot (x,y,z); horizontal 36 mm sensor; source original PNG dimensions are verified in separate finishing script.
cams={'wall-player-eye':{'eye':[2.73,1.65,1.75],'target':[2.,2.65,.47],'lens':50,'width':640,'height':570},'wall-fit-detail':{'eye':[2.43,2.35,.93],'target':[2.,2.74,.48],'lens':52,'width':640,'height':510}}
def norm(v):return v/np.linalg.norm(v,axis=-1,keepdims=True)
def pieces(fr):
 out=[]
 for a in fr['native_mesh_instances']:
  T=np.asarray(a['world']);A=T[:3].T;P=T[3];out.append((a['source_index'],F[a['shape_role']]@A.T+P,U[a['shape_role']],np.asarray(a['rgb']),float(a['opacity']),P))
 return out
def hit(tri,eye,V):
 E1=tri[:,1]-tri[:,0];E2=tri[:,2]-tri[:,0];T=eye-tri[:,0];q=np.cross(T,E1);P=np.cross(V[:,None,:],E2[None]);det=(P*E1[None]).sum(2);s=np.where(abs(det)>1e-10,det,1.);u=(P*T[None]).sum(2)/s;v=(V[:,None,:]*q[None]).sum(2)/s;t=(q*E2).sum(1)[None]/s
 D=np.where((abs(det)>1e-10)&(u>=0)&(v>=0)&(u+v<=1)&(t>0),t,np.inf);i=D.argmin(1)
 o=np.arange(len(V));return D[o,i],i,u[o,i],v[o,i]
def render(I,cam,fr,ss=4,disabled=False,wrong=False):
 eye=np.array(cam['eye']);f=norm(np.array(cam['target'])-eye);right=norm(np.cross(f,[0,1,0]));up=norm(np.cross(right,f));lens=cam['lens'];H,W=I.shape[:2];J=I.copy();rows=[];B=[]
 for k,tri,UV,rgb,alpha,P in sorted(pieces(fr),key=lambda z:(z[-1]-eye)@f,reverse=True):
  if disabled or alpha<.001:continue
  v=tri-eye;z=v@f
  if z.min()<.02:continue
  X=(.5+(v@right)/z*lens/36)*W;Y=(.5+(v@up)/z*lens/36*W/H)*H
  x0=max(0,int(np.floor(X.min())));x1=min(W,int(np.ceil(X.max())));y0=max(0,int(np.floor(Y.min())));y1=min(H,int(np.ceil(Y.max())))
  if x0>=x1 or y0>=y1:continue
  yy,xx=np.mgrid[y0:y1,x0:x1];dy,dx=np.meshgrid((np.arange(ss)+.5)/ss,(np.arange(ss)+.5)/ss,indexing='ij')
  X=xx.ravel()[:,None]+dx.ravel();Y=yy.ravel()[:,None]+dy.ravel();V=norm(f+(X.reshape(-1,1)/W-.5)*36/lens*right+(Y.reshape(-1,1)/H-.5)*36*H/W/lens*up)
  t,idx,u,v=hit(tri,eye,V);uv=UV[idx,0]*(1-u-v)[:,None]+UV[idx,1]*u[:,None]+UV[idx,2]*v[:,None]
  rad=np.linalg.norm((uv-.5)*2,axis=1);z=np.clip((rad-.48)/(1.04-.48),0,1);edge=1-z*z*(3-2*z)
  ok=np.isfinite(t)&(edge*alpha>=.001);vis=np.zeros(len(V));rejected=0
  for i in np.flatnonzero(ok):
   h=tree.ray_cast(Vector(eye),Vector(V[i]),140.)[3]
   if not wrong and h is not None and h<t[i]:rejected+=1;continue
   vis[i]=edge[i]
  # Source approximation to actual native unshaded ornamental facet normal tone.
  face=norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]));tone=.86+.14*np.abs(face@f)
  a=vis.reshape(-1,ss*ss).mean(1)*alpha;w=(vis*tone[idx]).reshape(-1,ss*ss).mean(1)*alpha
  J[yy.ravel(),xx.ravel(),:3]=J[yy.ravel(),xx.ravel(),:3]*(1-a[:,None])+rgb*w[:,None]
  J[yy.ravel(),xx.ravel(),3]=J[yy.ravel(),xx.ravel(),3]*(1-a)+a
  rows.append({'piece':k,'actual_mesh_ray_hits':int(ok.sum()),'visible_samples':int((vis>0).sum()),'rejected_actual_opaque_samples':rejected,'positive_pixels':int((a>0).sum()),'roi_bottom_origin':[x0,y0,x1,y1]});B.append([x0,y0,x1,y1])
 return J,{'phase':fr['phase'],'pieces':rows,'actual_visible_pieces':sum(a['visible_samples']>0 for a in rows),'actual_visible_samples':sum(a['visible_samples']for a in rows),'actual_opaque_rejected':sum(a['rejected_actual_opaque_samples']for a in rows),'roi_bottom_origin':[min(x[0]for x in B),min(x[1]for x in B),max(x[2]for x in B),max(x[3]for x in B)]if B else [0,0,0,0]}

def sparse(a):
 Y,X=np.where(a[:,:,3]>0.);return [[int(x),int(y),*map(float,a[y,x])]for x,y in zip(X,Y)]
stats=[];neg=[]
def negative(fr):
 for k,tri,uv,rgb,alpha,center in pieces(fr):
  if alpha<.18:continue
  eye=np.array([center[0],center[1],.16]);targets=tri.mean(1);V=norm(targets-eye);t,ix,u,v=hit(tri,eye,V);ok=np.isfinite(t)
  D=np.array([(lambda h:h if h is not None else np.inf)(tree.ray_cast(Vector(eye),Vector(vec),4.)[3])for vec in V]);return int(ok.sum()),int((ok&(D<t)).sum())
 return 0,0
for j,fr in enumerate(frames):
 rows={}
 for k,c in cams.items():
  blank=np.zeros((c['height'],c['width'],4),np.float64);A,m=render(blank,c,fr,5);B,w=render(blank,c,fr,5,wrong=True)
  rows[k]={'actual_meta':m,'no_depth_meta':w,'actual_alpha_samples':sparse(A),'wrong_depth_samples':sparse(B)}
 neg.append(negative(fr));stats.append(rows)
assert sum(a[1]for a in neg)>0
(out/'replay-source.json').write_text(json.dumps({'scope':'Actual runtime captured geometry and opacity, original camera projection, nearest opaque receiver sample; sparse premultiplied alpha/color samples for display-composition of exact prior stock source PNGs. Not real-time rendered pixels.','native_source_sha256':sha(raw),'original_native_receiver_manifest_sha256':sha(inp/'source-manifest.json'),'original_native_triangles':len(V)//3,'cameras':cams,'frames':stats,'actual_wrong_depth_behind_wall_negatives':neg},separators=(',',':'))+'\n')
print('Original native receiver tris',len(V)//3,'behind-wall rejected',sum(a[1]for a in neg),'of',sum(a[0]for a in neg))
