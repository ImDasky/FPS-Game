"""Actual native closed decorative warm flecks source optical replay on retained original Wicklow exterior entry wall.
Purely art, no fire, heat, actual light, physical process or native GPU."""
from pathlib import Path
import json,sys,hashlib,numpy as np,bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
r=Path(__file__).resolve().parents[1];inp=Path(sys.argv[sys.argv.index('--')+1]).resolve();sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pin=json.loads((r/'source/original-host-custody.json').read_text())['prior_exact_retained_optical_reference_files']
for k,v in pin.items():p=inp/k;assert p.stat().st_size==v['bytes']and sha(p)==v['sha256']
ref=json.loads((inp/'reference.json').read_text());raw=r/'tests/native-motion-primary.json';native=json.loads(raw.read_text());F=[np.asarray(a).reshape(-1,3,3)for a in native['actual_native_closed_face_vertices_by_role']];assert [len(a)for a in F]==[276,276];U=[np.asarray(a).reshape(-1,3,2)for a in native['actual_native_face_uv_by_role']];frames=native['actual_native_motion_frames'];assert len(frames)==48
D=np.load(inp/'actual-opaque-ray-mesh.npz');tree=BVHTree.FromPolygons(D['verts'].tolist(),D['faces'].tolist(),all_triangles=True)
def norm(v):return v/np.linalg.norm(v,axis=-1,keepdims=True)
sc=bpy.context.scene;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=0.;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.color_depth='8'
def read(p):
 im=bpy.data.images.load(str(p),check_existing=False);W,H=im.size;v=np.empty(W*H*4,np.float32);im.pixels.foreach_get(v);a=v.reshape(H,W,4)[:,:,:3].copy();bpy.data.images.remove(im);return a
def wr(p,I):
 H,W,_=I.shape;im=bpy.data.images.new('Actual native ornamental fleck source replay',width=W,height=H,alpha=True,float_buffer=True);x=np.concatenate([I.astype(np.float32),np.ones((H,W,1),np.float32)],2);im.pixels.foreach_set(x.ravel());im.save_render(str(p),scene=sc);bpy.data.images.remove(im)
# Exact original baked plaster maps and native source resource paths; CPU base-color sample and a clearly approximate original ambient/directional response, not native PBR parity.
host=Path(sys.argv[sys.argv.index('--')+3]);stock=json.loads((r/'source/original-host-custody.json').read_text())['original_plaster_material_source_pin']
for k,v in stock.items():
 p=host/k;assert p.stat().st_size==v["bytes"]and sha(p)==v["sha256"]
base=read(host/'textures/TEX_URB_Plaster_Painted_001_BaseColor.png')
texH,texW=base.shape[:2]
def surf(uv):
 # Native imported UV convention already flips OBJ V, Blender source image bottom origin.
 ix=np.clip(np.round(uv[:,0]*(texW-1)).astype(int),0,texW-1);iy=np.clip(np.round((1.-uv[:,1])*(texH-1)).astype(int),0,texH-1)
 return base[iy,ix]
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
  edge=np.ones(len(V))
  ok=np.isfinite(t)&(edge*alpha>=.001);vis=np.zeros(len(V));rejected=0
  for i in np.flatnonzero(ok):
   h=tree.ray_cast(Vector(eye),Vector(V[i]),140.)[3]
   if not wrong and h is not None and h<t[i]:rejected+=1;continue
   vis[i]=edge[i]
  # Closed true source geometry normal response with representative diffuse daylight/room bounce, not measured game shader lighting. Subpixel PBR source base map only, native roughness/normal maps remain bound.
  face=norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]));N=face[idx].copy();N=np.where((N*V).sum(1)[:,None]>0,-N,N)
  point=norm(np.array([-.74,.42,.53]));ndl=np.maximum(0.,N@point);illum=np.array([.54,.55,.54])+ndl[:,None]*np.array([.65,.57,.50])
  underside=np.where(uv[:,0,None]>=.50,np.array([.60,.56,.51]),np.ones((1,3)))
  ca=surf(uv)*rgb[None,:]*illum*underside
  a=vis.reshape(-1,ss*ss).mean(1)*alpha;premult=(ca*vis[:,None]).reshape(-1,ss*ss,3).mean(1)*alpha
  J[yy.ravel(),xx.ravel()]=J[yy.ravel(),xx.ravel()]*(1-a[:,None])+premult
  rows.append({'piece':k,'actual_mesh_ray_hits':int(ok.sum()),'visible_samples':int((vis>0).sum()),'rejected_actual_opaque_samples':rejected,'positive_pixels':int((a>0).sum()),'roi_bottom_origin':[x0,y0,x1,y1]});B.append([x0,y0,x1,y1])
 return J,{'phase':fr['phase'],'pieces':rows,'actual_visible_pieces':sum(a['visible_samples']>0 for a in rows),'actual_visible_samples':sum(a['visible_samples']for a in rows),'actual_opaque_rejected':sum(a['rejected_actual_opaque_samples']for a in rows),'roi_bottom_origin':[min(x[0]for x in B),min(x[1]for x in B),max(x[2]for x in B),max(x[3]for x in B)]if B else [0,0,0,0]}

names=['street','side'];I={n:read(inp/(n+'.exr'))for n in names};stats=[]
for i,fr in enumerate(frames):
 s=[render(I[n],ref['cameras'][n],fr,3)[1]for n in names]
 stats.append((i,min(a['actual_visible_pieces']for a in s),sum(a['actual_visible_samples']for a in s),s))
geometry_phase=max(stats,key=lambda x:(x[1],x[2]))[0]
selected=int(sys.argv[sys.argv.index('--')+4]) if len(sys.argv)>sys.argv.index('--')+4 else geometry_phase;print('Actual source chosen phase',selected,flush=True)
for n in names:
 baseI=I[n];cam=ref['cameras'][n];A,m=render(baseI,cam,frames[selected],6);B,om=render(baseI,cam,frames[selected],6,True);N,w=render(baseI,cam,frames[selected],6,wrong=True)
 assert np.array_equal(baseI,B) and np.any(A!=baseI)
 for fr in [frames[0],frames[-1]]:assert np.array_equal(baseI,render(baseI,cam,fr,3)[0])
 for tag,J in [('clear',baseI),('active',A),('disabled',B),('no-depth-negative',N)]:wr(r/'previews'/f'{n}-{tag}.png',J)
 rec={'scope':'Actual native source mesh triangles, UVs, source plaster color and original opaque native geometry. Exact prior original rendered camera EXR. Approximate diffuse room lighting, not game GPU and no actual physical debris or real destruction.','selected_native_frame':selected,'actual_source_original_exr_sha256':sha(inp/(n+'.exr')),'actual_native_motion_sha256':sha(raw),'actual_camera':cam,'actual_native_projected':m,'wrong_depth':w,'actual_clear_disabled_and_both_endpoint_exact':True}
 (r/'evidence'/f'{n}-optical.json').write_text(json.dumps(rec,indent=2)+'\n');print(n,m['actual_visible_pieces'],m['actual_visible_samples'],m['actual_opaque_rejected'],flush=True)
 out=Path(sys.argv[sys.argv.index('--')+2])/(n+'-frames');out.mkdir(exist_ok=True,parents=True)
 if not (out/'047.png').exists():
  for i,fr in enumerate(frames):wr(out/f'{i:03}.png',render(baseI,cam,fr,4)[0])
neg=[]
for i,fr in enumerate(frames):
 for k,tri,UV,rgb,alpha,P in pieces(fr):
  if alpha<.18:continue
  eye=np.array([P[0],P[1],-.42]);targets=tri.mean(1);V=norm(targets-eye);t,ix,u,v=hit(tri,eye,V);good=np.isfinite(t);D=np.array([(lambda h:h if h is not None else np.inf)(tree.ray_cast(Vector(eye),Vector(vec),3.)[3])for vec in V])
  neg.append({'frame':i,'piece':k,'actual_mesh_hit':int(good.sum()),'actual_opaque_ground_or_wall_preceded':int((good&(D<t)).sum())})
assert sum(x['actual_opaque_ground_or_wall_preceded']for x in neg)>0
(r/'evidence/actual-source-wall-occlusion-negative.json').write_text(json.dumps({'scope':'Actual original exterior wall, opposite side, genuine native geometry and source ray cast. No real-world process.','cases':neg,'eligible':sum(x['actual_mesh_hit']for x in neg),'blocked':sum(x['actual_opaque_ground_or_wall_preceded']for x in neg)},indent=2)+'\n')
print('Actual original wall-negative',sum(x['actual_opaque_ground_or_wall_preceded']for x in neg),sum(x['actual_mesh_hit']for x in neg))
