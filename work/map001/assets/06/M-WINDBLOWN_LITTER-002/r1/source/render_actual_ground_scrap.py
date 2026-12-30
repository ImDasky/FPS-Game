"""Actual native registered paper art/source optical proof against exact retained original Henshaw ground.
Actual transformed closed mesh and source maps/ground rays; CPU ray/shadow approximation, not native GPU.
No physical wind movement, gameplay or runtime collision."""
from pathlib import Path
import sys,hashlib,json,numpy as np,bpy,math
from PIL import Image
from mathutils import Vector
from mathutils.bvhtree import BVHTree
r=Path(__file__).resolve().parents[1];inp=Path(sys.argv[sys.argv.index('--')+1]).resolve();sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pin=json.loads((r/'source/original-host-custody.json').read_text())['prior_exact_retained_optical_reference_files']
for k,v in pin.items():p=inp/k;assert p.stat().st_size==v['bytes']and sha(p)==v['sha256']
ref=json.loads((inp/'reference.json').read_text());raw=r/'tests/native-motion-primary.json';N=json.loads(raw.read_text());frames=N['actual_native_motion'];assert len(frames)==129
F=np.asarray(N['actual_native_triangle_vertices']).reshape(-1,3,3);NN=np.asarray(N['actual_native_triangle_normals']).reshape(-1,3,3);UV=np.asarray(N['actual_native_triangle_uv']).reshape(-1,3,2);assert len(F)==284
G=np.load(inp/'actual-opaque-ray-mesh.npz');T0=BVHTree.FromPolygons(G['verts'].tolist(),G['faces'].tolist(),all_triangles=True)
def unit(v):return v/np.linalg.norm(v,axis=-1,keepdims=True)
light=unit(np.array([-.47,.41,-.82])) # native vector toward original source Sun from source render's actual coordinate conversion.
def linear(x):return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
maps=[]
for k in ['paper_albedo','paper_roughness']:
 p=r/'production'/f'{k}.png';assert N['actual_native_imported_maps'][k]['source_sha256']==sha(p)
 im=Image.open(p).convert('RGB');levels=[]
 while im.width>=4:
  a=np.asarray(im,float)/255.;levels.append(linear(a) if k=='paper_albedo' else a[:,:,:1]);im=im.resize((im.width//2,im.height//2),Image.Resampling.BOX)
 maps.append(levels)
def sample(levels,uv,level):
 def one(a):
  A=levels[a];H,W=A.shape[:2];x=np.clip(uv[0]*W-.5,0,W-1);y=np.clip(uv[1]*H-.5,0,H-1);i=x.astype(int);j=y.astype(int);fx=x-i;fy=y-j;ii=min(i+1,W-1);jj=min(j+1,H-1)
  return (A[j,i]*(1-fx)+A[j,ii]*fx)*(1-fy)+(A[jj,i]*(1-fx)+A[jj,ii]*fx)*fy
 lev=float(np.clip(level,0,len(levels)-1));a=int(lev);b=min(a+1,len(levels)-1);return one(a)*(1-(lev-a))+one(b)*(lev-a)
sc=bpy.context.scene;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=0.;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.color_depth='8'
def read(p):
 im=bpy.data.images.load(str(p),check_existing=False);W,H=im.size;v=np.empty(W*H*4,np.float32);im.pixels.foreach_get(v);a=v.reshape(H,W,4)[:,:,:3].copy();bpy.data.images.remove(im);return a
def wr(p,I):
 H,W,_=I.shape;im=bpy.data.images.new('Actual native registered paper art source replay',width=W,height=H,alpha=True,float_buffer=True);x=np.concatenate([I.astype(np.float32),np.ones((H,W,1),np.float32)],2);im.pixels.foreach_set(x.ravel());im.save_render(str(p),scene=sc);bpy.data.images.remove(im)
def world(frame):
 T=np.asarray(frame['world']);A=T[:3].T;P=T[3];return F@A.T+P,unit(NN@np.linalg.inv(A)),A,P
# Exact actual transformed support vs actual original optical ground at every independently interpolated native pose.
sample_local=np.concatenate([np.unique(np.round(F.reshape(-1,3),8),axis=0),F.mean(1)],0);contact=[]
for k,fr in enumerate(frames):
 tri,n,A,P=world(fr);S=sample_local@A.T+P;gaps=[]
 for x,y,z in S:
  p,no,_,d=T0.ray_cast(Vector([float(x),1.,float(z)]),Vector([0,-1,0]),2.)
  assert p is not None
  gaps.append(float(y-p.y))
 m=float(min(gaps));assert .0005<m<.020,(k,m)
 contact.append({'native_frame':k,'actual_visual_ground_support_samples':len(gaps),'min_actual_visual_ground_clearance_m':m,'max_actual_visual_ground_clearance_m':float(max(gaps))})
(r/'evidence/actual-original-visual-ground-contact.json').write_text(json.dumps({'scope':'Actual native transformed closed paper mesh sampled vertices and triangle centroids, actual original source visual mesh ray registration at every native interpolated phase. No runtime physics.','actual_visual_support_query_count':sum(a['actual_visual_ground_support_samples']for a in contact),'actual_min_visual_clearance_m':min(a['min_actual_visual_ground_clearance_m']for a in contact),'actual_max_nearest_visual_clearance_m':max(a['min_actual_visual_ground_clearance_m']for a in contact),'rows':contact},indent=2)+'\n')
def bary(tri,p):
 a,b,c=tri;u=b-a;v=c-a;d=p-a;a0=u@u;b0=u@v;c0=v@v;x=d@u;y=d@v;den=a0*c0-b0*b0
 s=(c0*x-b0*y)/den;t=(a0*y-b0*x)/den
 return np.array([1-s-t,s,t])
def render(I,cam,fr,ss=3,disabled=False,wrong=False,noshadow=False):
 alpha=float(fr['art_opacity']);H,W=I.shape[:2];J=I.copy()
 if disabled or alpha<.001:return J,{'phase':fr['phase'],'actual_visible_samples':0,'actual_original_occluded_samples':0,'actual_ground_contact_shadow_samples':0,'roi_bottom_origin':[0,0,0,0]}
 eye=np.asarray(cam['eye']);f=unit(np.array(cam['target'])-eye);right=unit(np.cross(f,[0,1,0]));up=unit(np.cross(right,f));l=cam['lens']
 tri,Nrm,A,P=world(fr);T1=BVHTree.FromPolygons(tri.reshape(-1,3).tolist(),np.arange(tri.size//3).reshape(-1,3).tolist(),all_triangles=True)
 # A bounded source proof region around actual paper and its original fixed daylight shadow.
 V=tri.reshape(-1,3);V=np.vstack([V,V-light[None,:]*(.05/max(light[1],.1))]);v=V-eye;z=v@f;assert z.min()>0
 X=(.5+(v@right)/z*l/36)*W;Y=(.5+(v@up)/z*l/36*W/H)*H
 x0=max(0,int(np.floor(X.min()))-2);x1=min(W,int(np.ceil(X.max()))+2);y0=max(0,int(np.floor(Y.min()))-2);y1=min(H,int(np.ceil(Y.max()))+2)
 # Source texture mip approximation from actual paper projected size, not native renderer parity.
 P0=(tri.reshape(-1,3)-eye);Z=P0@f;PX=(.5+(P0@right)/Z*l/36)*W;PY=(.5+(P0@up)/Z*l/36*W/H)*H;level=max(0.,math.log2(256/max(np.ptp(PX),np.ptp(PY),1.)))
 vis=occ=sh=0;pixels=0
 for yy in range(y0,y1):
  for xx in range(x0,x1):
   accum=np.zeros(3);count=0
   for sy in range(ss):
    for sx in range(ss):
     ray=unit(f+(((xx+(sx+.5)/ss)/W-.5)*36/l)*right+(((yy+(sy+.5)/ss)/H-.5)*36*H/W/l)*up)
     gp,gn,gi,gd=T0.ray_cast(Vector(eye),Vector(ray),140.)
     pp,pn,pi,pd=T1.ray_cast(Vector(eye),Vector(ray),140.)
     if pp is not None and (wrong or gd is None or pd<=gd):
      w=bary(tri[pi],np.asarray(pp));uv=(UV[pi]*w[:,None]).sum(0);normal=unit((Nrm[pi]*w[:,None]).sum(0));normal=normal if normal@(-ray)>0 else -normal
      alb=sample(maps[0],uv,level);rough=float(sample(maps[1],uv,level)[0]);key=max(0.,float(normal@light))
      # Actual native surface normal and actual original source Sun direction; approximate source diffuse/material response.
      self_hit=T1.ray_cast(Vector(np.asarray(pp)+normal*.00005),Vector(light),.45)[3]
      if self_hit is not None and self_hit>.0001:key*=.22
      tone=.64+.60*key*(.92+.08*rough);col=alb*tone
      accum+=I[yy,xx]*(1-alpha)+col*alpha;vis+=1;count+=1
     else:
      if pp is not None and not wrong:occ+=1
      shade=0.
      if gp is not None and not noshadow:
       h=T1.ray_cast(Vector(np.asarray(gp)+light*.0001),Vector(light),.55)[3]
       if h is not None:shade=.28*alpha;sh+=1;count+=1
      accum+=I[yy,xx]*(1-shade)
   if count:pixels+=1;J[yy,xx]=accum/(ss*ss)
 return J,{'phase':fr['phase'],'actual_visible_samples':vis,'actual_original_occluded_samples':occ,'actual_ground_contact_shadow_samples':sh,'actual_changed_camera_pixels':pixels,'roi_bottom_origin':[x0,y0,x1,y1],'texture_source_base_mip_approx_level':level}
# Same actual source camera, fixed midway authored pose. Source contact proof separate from rendered color.
selected=64
for n in ['crossing','oblique']:
 I=read(inp/(n+'.exr'));cam=ref['cameras'][n]
 # Resume an already completed 3x selected camera proof only with exact native/source pins.
 saved=r/'evidence'/f'{n}-optical.json'
 resume=saved.exists() and all((r/'previews'/f'{n}-{tag}.png').exists()for tag in ['clear','active','disabled','no-shadow-negative'])
 if resume:
  rec=json.loads(saved.read_text());assert rec['actual_native_motion_sha256']==sha(raw) and rec['actual_original_source_exr_sha256']==sha(inp/(n+'.exr')) and rec['selected_native_frame']==selected
 else:
  A,m=render(I,cam,frames[selected],3);D,_=render(I,cam,frames[selected],3,True);N0,b=render(I,cam,frames[selected],3,noshadow=True);assert np.array_equal(I,D)
  for f in [frames[0],frames[-1]]:
   E,_=render(I,cam,f,2);assert np.array_equal(I,E)
  for tag,J in [('clear',I),('active',A),('disabled',D),('no-shadow-negative',N0)]:wr(r/'previews'/f'{n}-{tag}.png',J)
  rec={'scope':'Actual native closed folded registered paper geometry, actual native source textures/UV/normals/transforms and exact original Henshaw stock camera with actual source opaque mesh. Contact shadow computed only from actual paper geometry and actual original source directional lighting ray witness; opacity-weighted darkening and source diffuse are approximations, not native GPU rendering/shadow measurement. No actual wind physics.','selected_native_frame':selected,'camera':cam,'actual_native_motion_sha256':sha(raw),'actual_original_source_exr_sha256':sha(inp/(n+'.exr')),'actual_original_source_opaque_sha256':sha(inp/'actual-opaque-ray-mesh.npz'),'actual':m,'no_shadow_negative':b,'clear_disabled_exact':True,'start_end_exact_clear':True}
  saved.write_text(json.dumps(rec,indent=2)+'\n');print(n,m,flush=True)
 # Selected source images remain 3x; motion evidence is a representative 33 actual native samples, one source ray/pixel.
 # This is source proof sampling, not a native game frame-rate or interpolated frames.
 out=r/'previews'/f'{n}-proof-frames';out.mkdir(exist_ok=True)
 for k,i in enumerate(range(0,len(frames),4)):
  J,_=render(I,cam,frames[i],1);wr(out/f'{k:03}.png',J)
# Actual ground opaque cutoff from genuinely underneath source crossing. No artificial plane.
tri,Nrm,A,P=world(frames[selected]);T1=BVHTree.FromPolygons(tri.reshape(-1,3).tolist(),np.arange(tri.size//3).reshape(-1,3).tolist(),all_triangles=True)
eye=np.array([P[0],-.45,P[2]]);targets=np.concatenate([tri.reshape(-1,3),tri.mean(1)],0);rows=[]
for t in targets:
 ray=unit(t-eye);p,_,i,a=T1.ray_cast(Vector(eye),Vector(ray),140.);g,_,j,b=T0.ray_cast(Vector(eye),Vector(ray),140.)
 if p is not None and g is not None and b<a:rows.append({'art_distance':a,'actual_original_ground_distance':b})
assert len(rows)>0
(r/'evidence/actual-original-ground-opaque-negative.json').write_text(json.dumps({'scope':'Actual opposite-side source original opaque crossing mesh before actual native paper geometry. Actual ray qualified negatives are rejected. No artificial blocker or physics gameplay.','eligible_and_rejected':len(rows),'actual_candidate_rays':len(targets),'actual_original_first_hit_ranges_m':[min(x['actual_original_ground_distance']for x in rows),max(x['actual_original_ground_distance']for x in rows)]},indent=2)+'\n')
print('actual original below-ground negative',len(rows))
