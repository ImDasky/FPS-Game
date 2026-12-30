"""Actual native normalized blend-shape source and real inert Marwick railing proof.
Purely local decorative cloth art, no actual wind dynamics/gameplay or GPU proof."""
from pathlib import Path
import sys,hashlib,json,numpy as np,bpy,math
from PIL import Image
from mathutils import Vector
from mathutils.bvhtree import BVHTree
r=Path(__file__).resolve().parents[1];inp=Path(sys.argv[sys.argv.index('--')+1]).resolve();sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pin=json.loads((r/'source/original-host-custody.json').read_text())['prior_exact_retained_optical_reference_files']
for k,v in pin.items():p=inp/k;assert p.stat().st_size==v['bytes']and sha(p)==v['sha256']
ref=json.loads((inp/'reference.json').read_text());raw=r/'tests/native-morph-primary.json';N=json.loads(raw.read_text());frames=N['actual_native_normalized_blend_weight_frames'];assert len(frames)==65
B=np.asarray(N['actual_native_base_triangle_vertices']).reshape(-1,3,3);LIFT=np.asarray(N['actual_native_lift_vertices']).reshape(-1,3,3);TWIST=np.asarray(N['actual_native_twist_vertices']).reshape(-1,3,3);UV=np.asarray(N['actual_native_base_uv']).reshape(-1,3,2)
BN=np.asarray(N['actual_native_base_normals']).reshape(-1,3,3);AN=np.asarray(N['actual_native_lift_normals']).reshape(-1,3,3);CN=np.asarray(N['actual_native_twist_normals']).reshape(-1,3,3);fixed=np.asarray(N['actual_native_fixed_anchor_indices']);assert B.shape==(284,3,3)
G=np.load(inp/'actual-opaque-ray-mesh.npz');tree=BVHTree.FromPolygons(G['verts'].tolist(),G['faces'].tolist(),all_triangles=True)
def unit(v):return v/np.linalg.norm(v,axis=-1,keepdims=True)
sun=unit(np.array([-3.95,2.75,3.65]));practical=np.array([.72,4.65,.65])
def lin(x):return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
maps=[]
for k in ['cloth_albedo','cloth_roughness']:
 p=r/'production'/f'{k}.png';assert N['actual_native_material_maps'][k]['source_sha256']==sha(p);im=Image.open(p).convert('RGB');L=[]
 while im.width>=4:
  a=np.asarray(im,float)/255.;L.append(lin(a)if k=='cloth_albedo' else a[:,:,:1]);im=im.resize((im.width//2,im.height//2),Image.Resampling.BOX)
 maps.append(L)
def sample(L,uv,level):
 def one(k):
  A=L[k];H,W=A.shape[:2];x=np.clip(uv[0]*W-.5,0,W-1);y=np.clip(uv[1]*H-.5,0,H-1);i=int(x);j=int(y);fx=x-i;fy=y-j;ii=min(i+1,W-1);jj=min(j+1,H-1)
  return (A[j,i]*(1-fx)+A[j,ii]*fx)*(1-fy)+(A[jj,i]*(1-fx)+A[jj,ii]*fx)*fy
 l=float(np.clip(level,0,len(L)-1));a=int(l);b=min(a+1,len(L)-1);return one(a)*(1-l+a)+one(b)*(l-a)
sc=bpy.context.scene;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=0.;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.color_depth='8'
def read(p):
 im=bpy.data.images.load(str(p),check_existing=False);W,H=im.size;v=np.empty(W*H*4,np.float32);im.pixels.foreach_get(v);a=v.reshape(H,W,4)[:,:,:3].copy();bpy.data.images.remove(im);return a
def wr(p,I):
 H,W,_=I.shape;im=bpy.data.images.new('Actual native snagged ornament source proof',width=W,height=H,alpha=True,float_buffer=True);x=np.concatenate([I.astype(np.float32),np.ones((H,W,1),np.float32)],2);im.pixels.foreach_set(x.ravel());im.save_render(str(p),scene=sc);bpy.data.images.remove(im)
def blend(fr):
 w0,w1=fr['actual_weights'];V=B*(1-w0-w1)+LIFT*w0+TWIST*w1;Norm=unit(BN*(1-w0-w1)+AN*w0+CN*w1);T=np.asarray(fr['actual_world']);M=T[:3].T;P=T[3]
 return V@M.T+P,unit(Norm@np.linalg.inv(M))
# True source opaque rail receiver proof: exact native stored positions, normalized weights and stock actual source mesh.
fits=[];fixed_refs=[];min_samples=100.;fixed_error=0.
for k,fr in enumerate(frames):
 V,_=blend(fr);flat=V.reshape(-1,3);lo=flat.min(0);hi=flat.max(0);assert np.allclose(lo,fr['actual_blended_world_bounds_min'],atol=2e-6) and np.allclose(hi,fr['actual_blended_world_bounds_max'],atol=2e-6)
 if k==0:fixed_refs=flat[fixed].copy()
 fixed_error=max(fixed_error,float(abs(flat[fixed]-fixed_refs).max()))
 gaps=[]
 for x,y,z in np.unique(np.round(flat,7),axis=0):
  q,_,_,d=tree.ray_cast(Vector([float(x),float(y),-3.20]),Vector([0,0,-1]),1.)
  if q is not None:gaps.append(float(z-q.z))
 assert len(gaps)>0 and min(gaps)>.001,(k,min(gaps))
 min_samples=min(min_samples,min(gaps));fits.append({'native_phase_index':k,'actual_source_surface_ray_hits':len(gaps),'min_actual_original_opaque_surface_gap_m':min(gaps),'actual_fixed_anchor_motion_error_m':fixed_error})
assert fixed_error<2e-6
(r/'evidence/actual-original-visual-rail-contact.json').write_text(json.dumps({'scope':'Actual retained original source guard/opaque mesh and actual reconstructed normalized native blend shapes along every native pose. Fixed anchored vertices remain stationary; all source front ray-qualified nearest surfaces behind art. No actual physical contact/cloth sim or GPU.','actual_original_surface_fit_rays':sum(x['actual_source_surface_ray_hits']for x in fits),'min_actual_source_opaque_gap_m':min_samples,'actual_fixed_edge_world_max_error_m':fixed_error,'poses':fits},indent=2)+'\n')
def bary(tri,p):
 a,b,c=tri;u=b-a;v=c-a;d=p-a;a0=u@u;b0=u@v;c0=v@v;x=d@u;y=d@v;den=a0*c0-b0*b0;s=(c0*x-b0*y)/den;t=(a0*y-b0*x)/den
 return np.array([1-s-t,s,t])
def render(I,cam,fr,ss=3,disabled=False,wrong=False):
 alpha=float(fr['actual_opacity']);H,W=I.shape[:2];J=I.copy()
 if disabled or alpha<.001:return J,{'phase':fr['phase'],'actual_visible_samples':0,'actual_original_opaque_rejected_samples':0,'roi_bottom_origin':[0,0,0,0]}
 eye=np.asarray(cam['eye']);f=unit(np.asarray(cam['target'])-eye);right=unit(np.cross(f,[0,1,0]));up=unit(np.cross(right,f));lens=cam['lens']
 tri,Norm=blend(fr);T1=BVHTree.FromPolygons(tri.reshape(-1,3).tolist(),np.arange(tri.size//3).reshape(-1,3).tolist(),all_triangles=True)
 v=tri-eye;z=v@f;assert z.min()>0
 X=(.5+(v@right)/z*lens/36)*W;Y=(.5+(v@up)/z*lens/36*W/H)*H
 x0=max(0,int(np.floor(X.min()))-2);x1=min(W,int(np.ceil(X.max()))+2);y0=max(0,int(np.floor(Y.min()))-2);y1=min(H,int(np.ceil(Y.max()))+2);level=max(0.,math.log2(256/max(x1-x0,y1-y0,1)))
 vis=occ=pixels=0
 for y in range(y0,y1):
  for x in range(x0,x1):
   total=np.zeros(3);got=False
   for sy in range(ss):
    for sx in range(ss):
     ray=unit(f+(((x+(sx+.5)/ss)/W-.5)*36/lens)*right+(((y+(sy+.5)/ss)/H-.5)*36*H/W/lens)*up)
     p,n,k,d=T1.ray_cast(Vector(eye),Vector(ray),140.)
     if p is None:total+=I[y,x];continue
     gd=tree.ray_cast(Vector(eye),Vector(ray),140.)[3]
     if not wrong and gd is not None and gd<d:occ+=1;total+=I[y,x];continue
     w=bary(tri[k],np.asarray(p));uv=(UV[k]*w[:,None]).sum(0);normal=unit((Norm[k]*w[:,None]).sum(0));normal=normal if normal@(-ray)>0 else -normal
     rgb=sample(maps[0],uv,level);rough=float(sample(maps[1],uv,level)[0])
     # Source-only local diffuse approximation using named prior source lights. No native scene-light parity claim.
     key=max(0.,float(normal@sun));fill=max(0.,float(normal@unit(practical-np.asarray(p))));tone=.28+.40*key*(.9+.1*rough)+.14*fill
     total+=I[y,x]*(1-alpha)+rgb*tone*alpha;vis+=1;got=True
   if got:J[y,x]=total/(ss*ss);pixels+=1
 return J,{'phase':fr['phase'],'actual_visible_samples':vis,'actual_original_opaque_rejected_samples':occ,'actual_visible_camera_pixels':pixels,'roi_bottom_origin':[x0,y0,x1,y1],'actual_source_mip_approx_level':level}
selected=27
for n in ['lower','upper']:
 I=read(inp/(n+'.exr'));cam=ref['cameras'][n];A,a=render(I,cam,frames[selected],3);D,_=render(I,cam,frames[selected],3,True);N0,b=render(I,cam,frames[selected],3,wrong=True);assert np.array_equal(I,D)
 for f in [frames[0],frames[-1]]:E,_=render(I,cam,f,2);assert np.array_equal(I,E)
 for tag,J in [('clear',I),('active',A),('disabled',D),('no-depth-negative',N0)]:wr(r/'previews'/f'{n}-{tag}.png',J)
 rec={'scope':'Actual normalized native blend mesh data/weights reconstructed over retained exact original opaque source geometry and camera. Original source maps and local neutral diffuse lighting approximation; not native GPU sorting/illumination or actual cloth physics.','selected_native_frame':selected,'camera':cam,'actual_native_morph_capture_sha256':sha(raw),'actual_original_source_exr_sha256':sha(inp/(n+'.exr')),'actual_original_source_opaque_sha256':sha(inp/'actual-opaque-ray-mesh.npz'),'actual':a,'wrong_no_depth':b,'actual_exact_clear_disabled':True,'actual_exact_start_end_clear':True}
 (r/'evidence'/f'{n}-optical.json').write_text(json.dumps(rec,indent=2)+'\n');print(n,a,flush=True)
 out=r/'previews'/f'{n}-frames';out.mkdir(exist_ok=True)
 for k,i in enumerate(range(0,len(frames),2)):J,_=render(I,cam,frames[i],1);wr(out/f'{k:03}.png',J)
# Original rear plaster wall source mask and true deformed ornamental mesh rays.
tri,_=blend(frames[selected]);T1=BVHTree.FromPolygons(tri.reshape(-1,3).tolist(),np.arange(tri.size//3).reshape(-1,3).tolist(),all_triangles=True);eye=np.array([1.3,2.10,-4.3]);targets=np.concatenate([tri.reshape(-1,3),tri.mean(1)],0)
eligible=0
for p in targets:
 ray=unit(p-eye);a=T1.ray_cast(Vector(eye),Vector(ray),140.)[3];b=tree.ray_cast(Vector(eye),Vector(ray),140.)[3]
 if a is not None and b is not None and b<a:eligible+=1
assert eligible>0
(r/'evidence/actual-original-rear-opaque-negative.json').write_text(json.dumps({'scope':'Actual deformed native cloth mesh ray samples behind actual original source opaque rear wall. Eligible original first surface before art rejected; no synthetic blocker or real cloth process.','actual_candidate_rays':len(targets),'actual_eligible_rejected':eligible},indent=2)+'\n');print('actual original opaque negative',eligible)
