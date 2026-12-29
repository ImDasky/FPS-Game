"""Actual native closed ornamental glint geometry source replay on retained original inert Holbeck pull.
No physical/electrical mechanism or native GPU; actual original opaque and glass source geometry."""
from pathlib import Path
import json,sys,hashlib,numpy as np,bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
r=Path(__file__).resolve().parents[1];inp=Path(sys.argv[sys.argv.index('--')+1]).resolve();sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pin=json.loads((r/'source/original-host-custody.json').read_text())['prior_exact_retained_optical_reference_files']
for k,v in pin.items():p=inp/k;assert p.stat().st_size==v['bytes']and sha(p)==v['sha256']
ref=json.loads((inp/'reference.json').read_text());raw=r/'tests/native-motion-primary.json';native=json.loads(raw.read_text());F=[np.asarray(a).reshape(-1,3,3)for a in native['actual_imported_native_face_vertices_by_role']];assert [len(a)for a in F]==[8,12];frames=native['actual_native_motion_frames'];assert len(frames)==36
D=np.load(inp/'actual-opaque-ray-mesh.npz');tree=BVHTree.FromPolygons(D['verts'].tolist(),D['faces'].tolist(),all_triangles=True)
G=np.load(inp/'actual-glass-ray-mesh.npz');glass=BVHTree.FromPolygons(G['verts'].tolist(),G['faces'].tolist(),all_triangles=True)
def norm(x):return x/np.linalg.norm(x,axis=-1,keepdims=True)
sc=bpy.context.scene;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=0.;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.color_depth='8'
def read(p):
 im=bpy.data.images.load(str(p),check_existing=False);W,H=im.size;b=np.empty(W*H*4,np.float32);im.pixels.foreach_get(b);A=b.reshape(H,W,4)[:,:,:3].copy();bpy.data.images.remove(im);return A
def wr(p,I):
 H,W,_=I.shape;im=bpy.data.images.new('Actual native ornamental art source replay',width=W,height=H,alpha=True,float_buffer=True);b=np.concatenate([I.astype(np.float32),np.ones((H,W,1),np.float32)],2);im.pixels.foreach_set(b.ravel());im.save_render(str(p),scene=sc);bpy.data.images.remove(im)
def pieces(fr):
 out=[]
 for a in fr['native_mesh_instances']:
  T=np.asarray(a['world']);A=T[:3].T;P=T[3];out.append((a['source_index'],F[a['shape_role']]@A.T+P,np.asarray(a['rgb']),float(a['opacity']),P))
 return out
def hit(tri,eye,V):
 E1=tri[:,1]-tri[:,0];E2=tri[:,2]-tri[:,0];T=eye-tri[:,0];q=np.cross(T,E1);P=np.cross(V[:,None,:],E2[None]);det=(P*E1[None]).sum(2);s=np.where(abs(det)>1e-10,det,1.);u=(P*T[None]).sum(2)/s;v=(V[:,None,:]*q[None]).sum(2)/s;t=(q*E2).sum(1)[None]/s
 return np.min(np.where((abs(det)>1e-10)&(u>=0)&(v>=0)&(u+v<=1)&(t>0),t,np.inf),1)
def render(I,cam,fr,ss=4,disabled=False,wrong=False):
 eye=np.array(cam['eye']);f=norm(np.array(cam['target'])-eye);right=norm(np.cross(f,[0,1,0]));up=norm(np.cross(right,f));lens=cam['lens'];H,W=I.shape[:2];J=I.copy();rows=[];B=[]
 for k,tri,rgb,alpha,P in sorted(pieces(fr),key=lambda z:(z[-1]-eye)@f,reverse=True):
  if disabled or alpha<.001:continue
  v=tri-eye;z=v@f
  if z.min()<.02:continue
  X=(.5+(v@right)/z*lens/36)*W;Y=(.5+(v@up)/z*lens/36*W/H)*H
  x0=max(0,int(np.floor(X.min())));x1=min(W,int(np.ceil(X.max())));y0=max(0,int(np.floor(Y.min())));y1=min(H,int(np.ceil(Y.max())))
  if x0>=x1 or y0>=y1:continue
  yy,xx=np.mgrid[y0:y1,x0:x1];dy,dx=np.meshgrid((np.arange(ss)+.5)/ss,(np.arange(ss)+.5)/ss,indexing='ij')
  X=xx.ravel()[:,None]+dx.ravel();Y=yy.ravel()[:,None]+dy.ravel();V=norm(f+(X.reshape(-1,1)/W-.5)*36/lens*right+(Y.reshape(-1,1)/H-.5)*36*H/W/lens*up)
  t=hit(tri,eye,V);ok=np.isfinite(t);vis=np.zeros(len(V));glass_count=0;rejected=0
  for i in np.flatnonzero(ok):
   h=tree.ray_cast(Vector(eye),Vector(V[i]),140.)[3]
   if not wrong and h is not None and h<t[i]:rejected+=1;continue
   vis[i]=1.
   loc,no,_,g=glass.ray_cast(Vector(eye),Vector(V[i]),140.)
   if loc is not None and g<t[i]:
    # Exact retained glass geometry witness; source-only artist transmission approximation.
    cos=abs(np.dot(np.asarray(no),V[i]));F=.04+.96*(1-cos)**5;vis[i]=(.989*(1-F))**2;glass_count+=1
  a=vis.reshape(-1,ss*ss).mean(1)*alpha;J[yy.ravel(),xx.ravel()]=J[yy.ravel(),xx.ravel()]*(1-a[:,None])+rgb*a[:,None]
  rows.append({'piece':k,'actual_mesh_ray_hits':int(ok.sum()),'visible_samples':int((vis>0).sum()),'rejected_actual_opaque_samples':rejected,'actual_glass_foreground_visible_samples':glass_count,'positive_pixels':int((a>0).sum()),'roi_bottom_origin':[x0,y0,x1,y1]});B.append([x0,y0,x1,y1])
 return J,{'phase':fr['phase'],'pieces':rows,'actual_visible_pieces':sum(a['visible_samples']>0 for a in rows),'actual_visible_samples':sum(a['visible_samples']for a in rows),'actual_opaque_rejected':sum(a['rejected_actual_opaque_samples']for a in rows),'actual_glass_foreground_samples':sum(a['actual_glass_foreground_visible_samples']for a in rows),'roi_bottom_origin':[min(x[0]for x in B),min(x[1]for x in B),max(x[2]for x in B),max(x[3]for x in B)]if B else [0,0,0,0]}
# Select the best actual fully visible interior frame. Street matching pose shows actual pane/opaque occlusion.
interior=read(inp/'interior.exr');cam=ref['cameras']['interior'];cand=[]
for i,fr in enumerate(frames):_,m=render(interior,cam,fr,3);cand.append((i,m))
selected=json.loads((r.parent/'r1/evidence/interior-optical.json').read_text())['selected_native_frame']
for n in ['interior','street']:
 I=read(inp/(n+'.exr'));cam=ref['cameras'][n];A,m=render(I,cam,frames[selected],5);D,_=render(I,cam,frames[selected],5,disabled=True);N,neg=render(I,cam,frames[selected],5,wrong=True);assert np.array_equal(I,D)
 for fr in [frames[0],frames[-1]]:E,_=render(I,cam,fr,3);assert np.array_equal(I,E)
 for tag,J in [('clear',I),('disabled',D),('active',A),('no-depth-negative',N)]:wr(r/'previews'/f'{n}-{tag}.png',J)
 m={'scope':'Actual original native inert window pull geometry, source original opaque and glass ray meshes and actual native transformed ornamental closed glints on exact retained original photographs. CPU source diagnostics, not native GPU/transparent sorting/real electrical sparks.','selected_native_frame':selected,'exact_R1_selected_frame_reused':True,'camera':cam,'native_motion_sha256':sha(raw),'actual_source_original_exr_sha256':sha(inp/(n+'.exr')),'actual_source_opaque_sha256':sha(inp/'actual-opaque-ray-mesh.npz'),'actual_source_glass_sha256':sha(inp/'actual-glass-ray-mesh.npz'),'actual':m,'wrong_no_depth':neg,'exact_original_clear_disabled':True,'exact_start_and_end_clear':True}
 (r/'evidence'/f'{n}-optical.json').write_text(json.dumps(m,indent=2)+'\n');print(n,'selected',selected,m['actual'],flush=True)
 out=r/'previews'/f'{n}-frames';out.mkdir(exist_ok=True)
 for i,fr in enumerate(frames):
  J,_=render(I,cam,fr,3);wr(out/f'{i:03}.png',J)
# Independent opposite original opaque control: rays from original exterior at actual native transformed shape sample locations.
res=[]
for label,eye in [('original-frame-exterior',np.array([.60,.62,.80])),('original-inert-handle-exterior',np.array([.68,.64,.38]))]:
 tested=blocked=0;rows=[]
 for k,tri,rgb,alpha,P in pieces(frames[selected]):
  if alpha<.001:continue
  targets=np.concatenate([tri.reshape(-1,3),tri.mean(1)],0);V=norm(targets-eye)
  t=hit(tri,eye,V);positive=np.isfinite(t);D=np.array([(lambda h:h if h is not None else np.inf)(tree.ray_cast(Vector(eye),Vector(v),140.)[3])for v in V]);E=positive&(D<t);R=E&~(positive&~E);tested+=int(E.sum());blocked+=int(R.sum());rows.append({'piece':k,'actual_source_geometry_hits':int(positive.sum()),'actual_original_opaque_before_art':int(E.sum()),'actual_rejected':int(R.sum())})
 assert tested==blocked and blocked>0
 res.append({'mode':label,'eligible':tested,'rejected':blocked,'pieces':rows})
(r/'evidence/actual-original-opaque-negative.json').write_text(json.dumps({'scope':'Actual stock original opaque source geometry occlusion at marked native glint locations. No electrical system or native GPU.','cases':res,'eligible_rejected':sum(x['rejected']for x in res)},indent=2)+'\n');print('Actual original opaque negatives',res)
