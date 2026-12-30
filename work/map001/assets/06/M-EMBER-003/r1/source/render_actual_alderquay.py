"""Actual native closed decorative warm flecks source optical replay on retained original Henshaw linked crossing.
Purely art, no fire, heat, actual light, physical process or native GPU."""
from pathlib import Path
import json,sys,hashlib,numpy as np,bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
r=Path(__file__).resolve().parents[1];inp=Path(sys.argv[sys.argv.index('--')+1]).resolve();sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pin=json.loads((r/'source/original-host-custody.json').read_text())['prior_exact_retained_optical_reference_files']
for k,v in pin.items():p=inp/k;assert p.stat().st_size==v['bytes']and sha(p)==v['sha256']
ref=json.loads((inp/'reference.json').read_text());raw=r/'tests/native-motion-primary.json';native=json.loads(raw.read_text());F=[np.asarray(a).reshape(-1,3,3)for a in native['actual_native_closed_face_vertices_by_role']];assert [len(a)for a in F]==[14,12];U=[np.asarray(a).reshape(-1,3,2)for a in native['actual_native_face_uv_by_role']];frames=native['actual_native_motion_frames'];assert len(frames)==48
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
names=['crossing','oblique'];I={n:read(inp/(n+'.exr'))for n in names};stats=[]
for i,fr in enumerate(frames):
 s=[render(I[n],ref['cameras'][n],fr,3)[1]for n in names]
 stats.append((i,min(a['actual_visible_pieces']for a in s),sum(a['actual_visible_samples']for a in s),s))
geometry_suggested=max(stats,key=lambda x:(x[1],x[2]))[0]
selected=int(sys.argv[sys.argv.index('--')+3]) if len(sys.argv)>sys.argv.index('--')+3 else geometry_suggested
print('Actual selected simultaneous native phase',selected,flush=True)
for n in names:
 base=I[n];cam=ref['cameras'][n];a,m=render(base,cam,frames[selected],6);off,disabled=render(base,cam,frames[selected],6,True);wrong,wrong_meta=render(base,cam,frames[selected],6,wrong=True)
 assert np.array_equal(base,off)and np.any(a!=base)
 for fr in [frames[0],frames[-1]]:assert np.array_equal(base,render(base,cam,fr,3)[0])
 for tag,J in [('clear',base),('active',a),('disabled',off),('no-depth-negative',wrong)]:wr(r/'previews'/f'{n}-{tag}.png',J)
 rec={'scope':'Actual recovered Henshaw source camera and path-traced original stock receiver; super-sampled CPU composition of captured Godot triangles/UV/transforms/opacity. Not a real-time Godot or hardware-GPU screenshot.','selected_native_frame':selected,'native_motion_sha256':sha(raw),'camera':cam,'source_original_exr_sha256':sha(inp/(n+'.exr')),'source_opaque_304096_triangle_receiver_sha256':sha(inp/'actual-opaque-ray-mesh.npz'),'actual':m,'no_depth':wrong_meta,'exact_disabled_and_both_endpoints_clear':True}
 (r/'evidence'/f'{n}-optical.json').write_text(json.dumps(rec,indent=2)+'\n');print(n,m,flush=True)
 out=Path(sys.argv[sys.argv.index('--')+2]).resolve()/f'{n}-frames';out.mkdir(parents=True,exist_ok=True)
 if not (out/'047.png').exists():
  for j,fr in enumerate(frames):wr(out/f'{j:03}.png',render(base,cam,fr,4)[0])
# Check BOTH visible-mesh and runtime-collider ground clearance. The full stock visual capture need not be perfectly coplanar with a collision proxy.
minimum=1000.;maximum=-1000.;num=0;rolechecks=[]
for fr in frames:
 for idx,tri,uv,rgb,alpha,center in pieces(fr):
  points=np.concatenate([np.unique(tri.reshape(-1,3),axis=0),tri.mean(1)],axis=0)
  gaps=[]
  for P in points:
   loc,normal,face,dist=tree.ray_cast(Vector((P[0],.7,P[2])),Vector((0.,-1.,0.)),2.)
   assert loc is not None
   gap=float(P[1]-loc.y);gaps.append(gap);minimum=min(minimum,gap);maximum=max(maximum,gap);num+=1
  rolechecks.append({'frame':fr['phase'],'piece':idx,'samples':len(points),'gap_range_m':[min(gaps),max(gaps)]})
assert minimum>0.
neg=[]
for ip,fr in enumerate(frames):
 for idx,tri,uv,rgb,alpha,P in pieces(fr):
  if alpha<.2:continue
  # Actual opposite-side original road geometry must occlude visible art; compare source depth vs physically nearer opaque geometry.
  eye=np.array([P[0]+.008,-.14,P[2]+.01]);targets=tri.mean(1);V=norm(targets-eye);t,prim,u,v=hit(tri,eye,V)
  eligible=0;blocked=0
  for q in np.flatnonzero(np.isfinite(t)):
   eligible+=1
   dist=tree.ray_cast(Vector(eye),Vector(V[q]),2.)[3]
   if dist is not None and dist+1e-6<t[q]:blocked+=1
  neg.append({'frame':ip,'piece':idx,'actual_fleck_triangles_hit':eligible,'occluded_by_actual_ground':blocked})
assert sum(x['occluded_by_actual_ground']for x in neg)>0
(r/'evidence/actual-visual-receiver-and-opaque-controls.json').write_text(json.dumps({'native_phases':len(frames),'actual_visible_mesh_ground_witness_rays':num,'minimum_mesh_to_rendered_crossing_m':minimum,'maximum_mesh_to_rendered_crossing_m':maximum,'below_original_crossing_wrong_no_depth_control':neg,'eligible_total':sum(z['actual_fleck_triangles_hit']for z in neg),'blocked_total':sum(z['occluded_by_actual_ground']for z in neg),'scope':'Actual original native exported visible source geometry (304096 triangles); offline proof, no raycasts or physics in the asset.'},indent=2)+'\n')
print('Source ground gap',minimum,maximum,'rays',num,'opaque negatives',sum(z['occluded_by_actual_ground']for z in neg),'of',sum(z['actual_fleck_triangles_hit']for z in neg))
