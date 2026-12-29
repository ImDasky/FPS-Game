"""Actual native mesh/attribute/transform capture raster on exact retained actual opaque source receiver.
Only source optical diagnostics, not native GPU, lighting parity or real wind/particle modeling."""
from pathlib import Path
import sys,json,math,hashlib,numpy as np,bpy
from PIL import Image
from mathutils import Vector
from mathutils.bvhtree import BVHTree
r=Path(__file__).resolve().parents[1];inp=Path(sys.argv[sys.argv.index('--')+1]).resolve()
j=json.loads((r/'source/original-host-custody.json').read_text())['retained_actual_optical_reference_files'];sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for n,v in j.items():p=inp/n;assert p.stat().st_size==v['bytes']and sha(p)==v['sha256']
ref=json.loads((inp/'reference.json').read_text());raw=r/'tests/native-motion-primary.json';actual=json.loads(raw.read_text())
frames=actual['actual_native_motion'];geo=actual['actual_native_mesh_roles'];assert len(frames)==36 and [len(a['vertices'])//3 for a in geo]==[220,304]
D=np.load(inp/'actual-opaque-ray-mesh.npz');opaque=BVHTree.FromPolygons(D['verts'].tolist(),D['faces'].tolist(),all_triangles=True)
def norm(v):return v/np.linalg.norm(v,axis=-1,keepdims=True)
light=norm(np.array([-.30,.84,.46]))
shape=[(np.array(a['vertices']).reshape(-1,3,3),np.array(a['normals']).reshape(-1,3,3),np.array(a['vertex_rgba']).reshape(-1,3,4)[:,:,:3],np.array(a['uv']).reshape(-1,3,2))for a in geo]
def lin(x):return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
maps=[]
for k,role in enumerate(['paper','leaf']):
 row=[]
 for suffix in ['albedo','roughness']:
  p=r/'production'/f'{role}_{suffix}.png'
  native=actual['actual_native_maps'][k][suffix+'_map']
  assert sha(p)==native['actual_source_file_sha256'] and native['width']==256 and native['height']==256
  im=Image.open(p).convert('RGB')
  levels=[]
  while im.width>=4:
   a=np.asarray(im,float)/255.;levels.append(lin(a) if suffix=='albedo' else a[:,:,:1]);im=im.resize((im.width//2,im.height//2),Image.Resampling.BOX)
  row.append(levels)
 maps.append(row)
def sample(layers,uv,level):
 def one(idx):
  A=layers[idx];H,W=A.shape[:2];x=np.clip(uv[:,0]*W-.5,0,W-1);y=np.clip(uv[:,1]*H-.5,0,H-1);i=x.astype(int);j=y.astype(int);fx=(x-i)[:,None];fy=(y-j)[:,None];ii=np.minimum(i+1,W-1);jj=np.minimum(j+1,H-1)
  return (A[j,i]*(1-fx)+A[j,ii]*fx)*(1-fy)+(A[jj,i]*(1-fx)+A[jj,ii]*fx)*fy
 lev=np.clip(level,0,len(layers)-1);a=int(lev);b=min(a+1,len(layers)-1);return one(a)*(1-(lev-a))+one(b)*(lev-a)

sc=bpy.context.scene;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=0.;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.color_depth='8'
def read(p):
 im=bpy.data.images.load(str(p),check_existing=False);W,H=im.size;v=np.empty(W*H*4,np.float32);im.pixels.foreach_get(v);I=v.reshape(H,W,4)[:,:,:3].copy();bpy.data.images.remove(im);return I
def wr(p,I):
 H,W,_=I.shape;im=bpy.data.images.new('Actual native capture CPU source replay',width=W,height=H,alpha=True,float_buffer=True);arr=np.concatenate([I.astype(np.float32),np.ones((H,W,1),np.float32)],2);im.pixels.foreach_set(arr.ravel());im.save_render(str(p),scene=sc);bpy.data.images.remove(im)
def pieces(frame):
 result=[]
 for k,a in enumerate(frame['native_mesh_instances']):
  T=np.asarray(a['world'],float);A=T[:3].T;V,N,C,U=shape[a['shape']];tint=np.asarray(a['instance_tint']);world=V@A.T+T[3];worldN=norm(N@np.linalg.inv(A))
  result.append((k,world,worldN,C*tint[None,None,:],U,a['shape'],float(a['opacity']),T[3]))
 return result
def hit(tri,eye,V):
 E1=tri[:,1]-tri[:,0];E2=tri[:,2]-tri[:,0];T=eye-tri[:,0];q=np.cross(T,E1);res=[]
 for a in range(0,len(V),1024):
  W=V[a:a+1024];P=np.cross(W[:,None,:],E2[None]);det=(P*E1[None]).sum(2);safe=np.where(abs(det)>1e-10,det,1.0)
  u=(P*T[None]).sum(2)/safe;v=(W[:,None,:]*q[None]).sum(2)/safe;dist=(q*E2).sum(1)[None]/safe
  valid=(abs(det)>1e-10)&(u>=0)&(v>=0)&(u+v<=1)&(dist>0)
  d=np.where(valid,dist,np.inf);i=d.argmin(1);o=np.arange(len(W));res.append((d[o,i],i,u[o,i],v[o,i]))
 return tuple(np.concatenate([x[k]for x in res])for k in range(4))
def render(I,cam,frame,ss=3,disabled=False,wrong=False):
 eye=np.array(cam['eye']);f=norm(np.array(cam['target'])-eye);right=norm(np.cross(f,[0,1,0]));up=norm(np.cross(right,f));lens=cam['lens'];H,W=I.shape[:2];out=I.copy()
 records=[];B=[]
 ordered=sorted(pieces(frame),key=lambda q:(q[-1]-eye)@f,reverse=True)
 for k,tri,NN,color,UV,role,alpha,pivot in ordered:
  if alpha<.001 or disabled:continue
  v=tri-eye;z=v@f
  if z.min()<.02:continue
  X=(.5+(v@right)/z*lens/36)*W;Y=(.5+(v@up)/z*lens/36*W/H)*H
  x0=max(0,int(np.floor(X.min())));x1=min(W,int(np.ceil(X.max())));y0=max(0,int(np.floor(Y.min())));y1=min(H,int(np.ceil(Y.max())))
  if x0>=x1 or y0>=y1:continue
  py,px=np.mgrid[y0:y1,x0:x1];pY,pX=np.meshgrid((np.arange(ss)+.5)/ss,(np.arange(ss)+.5)/ss,indexing='ij')
  Y=py.ravel()[:,None]+pY.ravel()[None];X=px.ravel()[:,None]+pX.ravel()[None]
  V=norm(f+(X.reshape(-1,1)/W-.5)*36/lens*right+(Y.reshape(-1,1)/H-.5)*36*H/W/lens*up)
  t,idx,u,v=hit(tri,eye,V);ok=np.isfinite(t);pos=np.flatnonzero(ok)
  D=np.full(len(V),np.inf)
  for i in ([] if wrong else pos):
   d=opaque.ray_cast(Vector(eye),Vector(V[i]),140.)[3]
   if d is not None:D[i]=d
  visible=ok if wrong else ok&(D>=t)
  Q=np.zeros((len(V),3));i=np.flatnonzero(visible);face=idx[i]
  if len(i):
   W0=(1-u[i]-v[i])[:,None];W1=u[i,None];W2=v[i,None]
   blend=lambda Z:Z[face,0]*W0+Z[face,1]*W1+Z[face,2]*W2
   uv=blend(UV);normal=norm(blend(NN));level=max(0.,np.log2(256/max(x1-x0,y1-y0,1)));albedo=sample(maps[role][0],uv,level);rough=sample(maps[role][1],uv,level)
   tone=.70+(.24+.06*(1.-rough))*np.maximum(0,normal@light)[:,None]
   Q[i]=blend(color)*albedo*tone
  A=visible.reshape(-1,ss*ss).sum(1)*alpha/(ss*ss);rgb=Q.reshape(-1,ss*ss,3).sum(1)*alpha/(ss*ss)
  out[py.ravel(),px.ravel()]=out[py.ravel(),px.ravel()]*(1-A[:,None])+rgb
  records.append({'source_piece_index':k,'actual_ray_triangle_hits':int(ok.sum()),'visible_ray_samples':int(visible.sum()),'actual_opaque_blocked_samples':int((ok&~visible).sum()),'actual_pixels_positive_coverage':int((A>0).sum()),'roi_bottom_origin':[x0,y0,x1,y1]})
  B.append([x0,y0,x1,y1])
 return out,{'native_phase':frame['phase'],'pieces':records,'visible_piece_count':sum(a['visible_ray_samples']>0 for a in records),'actual_visible_ray_samples':sum(a['visible_ray_samples']for a in records),'actual_opaque_blocked_samples':sum(a['actual_opaque_blocked_samples']for a in records),'roi_bottom_origin':[min(x[0]for x in B),min(x[1]for x in B),max(x[2]for x in B),max(x[3]for x in B)]if B else [0,0,0,0]}
for n in ['street','side']:
 cam=ref['cameras'][n];I=read(inp/(n+'.exr'));metrics=[]
 for k in range(0,len(frames),3):
  _,m=render(I,cam,frames[k],2);metrics.append((k,m))
 # Select actual source pose where all possible pieces read, then maximize native geometry coverage.
 k=json.loads((r.parent/'r1/evidence'/f'{n}-optical.json').read_text())['selected_frame'];prior={'same_prior_R1_native_pose':k}
 A,active=render(I,cam,frames[k],4);D,disabled=render(I,cam,frames[k],4,True);W,wrong=render(I,cam,frames[k],4,wrong=True)
 assert np.array_equal(I,D)
 for f in [frames[0],frames[-1]]:
  E,_=render(I,cam,f,3);assert np.array_equal(I,E)
 for tag,J in [('clear',I),('active',A),('disabled',D),('no-depth-negative',W)]:wr(r/'previews'/f'{n}-{tag}.png',J)
 # One actual intermediate pose, no alternate camera or source substitution.
 E,_=render(I,cam,frames[11],3);wr(r/'previews'/f'{n}-earlier.png',E)
 rec={'scope':'Actual native closed folded paper/dry leaf meshes, captured colors/normals/UV/transforms/tints/opacity + actual source opaque geometry. Actual source CPU ray intersections/compositing; not native GPU or scene-light parity.','actual_retained_original_exr_sha256':sha(inp/(n+'.exr')),'actual_retained_opaque_ray_sha256':sha(inp/'actual-opaque-ray-mesh.npz'),'actual_native_motion_sha256':sha(raw),'actual_native_maps':actual['actual_native_maps'],'fixed_exact_prior_R1_selected_pose':True,'camera':cam,'selected_frame':k,'selected':active,'actual_clear_disabled_array_equal':True,'actual_start_end_clear':True,'all_poses':[m for _,m in metrics]}
 (r/'evidence'/f'{n}-optical.json').write_text(json.dumps(rec,indent=2)+'\n');print(n,'selected',k,active,flush=True)
 out=r/'previews'/f'{n}-frames';out.mkdir(exist_ok=True)
 for k,frame in enumerate(frames):
  J,_=render(I,cam,frame,2);wr(out/f'{k:03}.png',J)
# Independent source ray cutoff negatives with true opposite side original floor and façade.
neg=[]
frame=frames[18]
for mode,eye in [('below-original-pavement',np.array([1.01,-.43,1.08])),('behind-original-facade',np.array([.73,.42,-.55]))]:
 tested=blocked=0;cases=[]
 for k,tri,N,C,U,role,alpha,p in pieces(frame):
  if alpha<.001:continue
  targets=np.concatenate([tri.mean(1),tri.reshape(-1,3)],0);V=norm(targets-eye);t,_,_,_=hit(tri,eye,V);positive=np.isfinite(t)
  D=np.array([(lambda d:d if d is not None else np.inf)(opaque.ray_cast(Vector(eye),Vector(v),140.)[3])for v in V])
  eligible=positive&(D<t);after=positive&~eligible;rejected=eligible&~after
  tested+=int(eligible.sum());blocked+=int(rejected.sum());cases.append({'piece':k,'actual_geometry_intersection_rays':int(positive.sum()),'actual_original_surface_before_art':int(eligible.sum()),'rejected':int(rejected.sum())})
 assert tested==blocked and blocked>0
 neg.append({'mode':mode,'actual_eligible':tested,'actual_rejected':blocked,'cases':cases})
(r/'evidence/actual-original-opaque-negative.json').write_text(json.dumps({'scope':'Actual original floor and facade meshes intersect before actual native transformed paper/leaf triangles, not synthetic planes. Exact source only; not GPU.','actual_cases':neg,'total_eligible_rejected':sum(x['actual_rejected']for x in neg)},indent=2)+'\n');print('negative',neg,flush=True)
