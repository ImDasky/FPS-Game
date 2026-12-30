"""Actual native closed decorative warm flecks source optical replay on retained original Marwick stair.
Purely art, no fire, heat, actual light, physical process or native GPU."""
from pathlib import Path
import json,sys,hashlib,numpy as np,bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
r=Path(__file__).resolve().parents[1];inp=Path(sys.argv[sys.argv.index('--')+1]).resolve();sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pin=json.loads((r/'source/original-host-custody.json').read_text())['prior_exact_retained_optical_reference_files']
for k,v in pin.items():p=inp/k;assert p.stat().st_size==v['bytes']and sha(p)==v['sha256']
ref=json.loads((inp/'reference.json').read_text());raw=r/'tests/native-motion-primary.json';native=json.loads(raw.read_text());F=[np.asarray(a).reshape(-1,3,3)for a in native['actual_native_closed_face_vertices_by_role']];assert [len(a)for a in F]==[18,10];U=[np.asarray(a).reshape(-1,3,2)for a in native['actual_native_face_uv_by_role']];frames=native['actual_native_motion_frames'];assert len(frames)==48
D=np.load(inp/'actual-opaque-ray-mesh.npz');tree=BVHTree.FromPolygons(D['verts'].tolist(),D['faces'].tolist(),all_triangles=True)
def norm(v):return v/np.linalg.norm(v,axis=-1,keepdims=True)
sc=bpy.context.scene;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=0.;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.color_depth='8'
def read(p):
 im=bpy.data.images.load(str(p),check_existing=False);W,H=im.size;v=np.empty(W*H*4,np.float32);im.pixels.foreach_get(v);a=v.reshape(H,W,4)[:,:,:3].copy();bpy.data.images.remove(im);return a
def wr(p,I):
 H,W,_=I.shape;im=bpy.data.images.new('Actual native ornamental fleck source replay',width=W,height=H,alpha=True,float_buffer=True);x=np.concatenate([I.astype(np.float32),np.ones((H,W,1),np.float32)],2);im.pixels.foreach_set(x.ravel());im.save_render(str(p),scene=sc);bpy.data.images.remove(im)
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
  J[yy.ravel(),xx.ravel()]=J[yy.ravel(),xx.ravel()]*(1-a[:,None])+rgb*w[:,None]
  rows.append({'piece':k,'actual_mesh_ray_hits':int(ok.sum()),'visible_samples':int((vis>0).sum()),'rejected_actual_opaque_samples':rejected,'positive_pixels':int((a>0).sum()),'roi_bottom_origin':[x0,y0,x1,y1]});B.append([x0,y0,x1,y1])
 return J,{'phase':fr['phase'],'pieces':rows,'actual_visible_pieces':sum(a['visible_samples']>0 for a in rows),'actual_visible_samples':sum(a['visible_samples']for a in rows),'actual_opaque_rejected':sum(a['rejected_actual_opaque_samples']for a in rows),'roi_bottom_origin':[min(x[0]for x in B),min(x[1]for x in B),max(x[2]for x in B),max(x[3]for x in B)]if B else [0,0,0,0]}
lower=read(inp/'lower.exr');upper=read(inp/'upper.exr');c=[]
for i,fr in enumerate(frames):
 _,a=render(lower,ref['cameras']['lower'],fr,3);_,b=render(upper,ref['cameras']['upper'],fr,3)
 c.append((i,a['actual_visible_pieces']+b['actual_visible_pieces'],a['actual_visible_samples']+b['actual_visible_samples']))
selected=json.loads((r.parent/'r1/evidence/lower-optical.json').read_text())['selected_native_frame']
for n in ['lower','upper']:
 I=read(inp/(n+'.exr'));cam=ref['cameras'][n];A,m=render(I,cam,frames[selected],5);D,_=render(I,cam,frames[selected],5,True);N,w=render(I,cam,frames[selected],5,wrong=True);assert np.array_equal(I,D)
 for fr in [frames[0],frames[-1]]:
  E,_=render(I,cam,fr,3);assert np.array_equal(I,E)
 for tag,J in [('clear',I),('active',A),('disabled',D),('no-depth-negative',N)]:wr(r/'previews'/f'{n}-{tag}.png',J)
 rec={'scope':'Actual native closed warm ornamental mesh and transform capture on exact original Marwick source camera and actual opaque geometry; approximate neutral native art-normal tone, not GPU, actual heat/fire/light/particle simulation.','selected_native_frame':selected,'exact_R1_selected_phase_reused':True,'actual_native_uv_soft_silhouette_source_replay':True,'camera':cam,'native_motion_sha256':sha(raw),'actual_source_original_exr_sha256':sha(inp/(n+'.exr')),'actual_source_opaque_sha256':sha(inp/'actual-opaque-ray-mesh.npz'),'actual':m,'wrong_no_depth':w,'exact_original_clear_disabled':True,'exact_start_end_clear':True}
 (r/'evidence'/f'{n}-optical.json').write_text(json.dumps(rec,indent=2)+'\n');print(n,selected,m,flush=True)
 out=r/'previews'/f'{n}-frames';out.mkdir(exist_ok=True)
 for i,fr in enumerate(frames):J,_=render(I,cam,fr,3);wr(out/f'{i:03}.png',J)
res=[]
for mode,eye in [('behind-actual-original-rear-wall',np.array([1.25,2.14,-4.30])),('below-actual-original-landing',np.array([1.25,1.05,-3.02]))]:
 tot=blocked=0;rows=[]
 for k,tri,UV,rgb,alpha,P in pieces(frames[selected]):
  if alpha<.001:continue
  targets=np.concatenate([tri.reshape(-1,3),tri.mean(1)],0);V=norm(targets-eye);t,idx,u,v=hit(tri,eye,V);uv=UV[idx,0]*(1-u-v)[:,None]+UV[idx,1]*u[:,None]+UV[idx,2]*v[:,None];d0=np.clip((np.linalg.norm((uv-.5)*2,axis=1)-.48)/(1.04-.48),0,1);pos=np.isfinite(t)&((1-d0*d0*(3-2*d0))*alpha>=.001)
  D=np.array([(lambda h:h if h is not None else np.inf)(tree.ray_cast(Vector(eye),Vector(v),140.)[3])for v in V]);eligible=pos&(D<t);reject=eligible&~(pos&~eligible);tot+=int(eligible.sum());blocked+=int(reject.sum())
  rows.append({'piece':k,'actual_geometry_hit_rays':int(pos.sum()),'actual_original_before_art':int(eligible.sum()),'actual_rejected':int(reject.sum())})
 assert tot==blocked and blocked>0;res.append({'mode':mode,'eligible':tot,'rejected':blocked,'pieces':rows})
(r/'evidence/actual-original-opaque-negative.json').write_text(json.dumps({'scope':'Actual original rear wall and landing source opposite-side opaque depth control, native art geometry intersections. Not native GPU or actual physical particle process.','cases':res,'actual_eligible_rejected':sum(x['rejected']for x in res)},indent=2)+'\n');print('actual opaque negatives',res)
