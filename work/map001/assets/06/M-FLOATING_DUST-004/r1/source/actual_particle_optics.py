"""Actual original door mesh-depth + exact native authored tiny quad positions.
CPU supersampled particle shader replay of actual existing linear photographs. Native GPU output remains unverified."""
import json,sys,math,hashlib
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
r=Path(__file__).resolve().parents[1];root=Path(sys.argv[sys.argv.index('--')+1]).resolve();m=json.loads((root/'reference.json').read_text())
reg=json.loads((r/'source/registered-original-sun-motes.json').read_text());motes=reg['motes'];sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
D=np.load(root/'actual-opaque-ray-mesh.npz');tree=BVHTree.FromPolygons(D['verts'].tolist(),D['faces'].tolist(),all_triangles=True)
sc=bpy.context.scene;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=0
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.color_depth='8'
def norm(a):return a/np.linalg.norm(a,axis=-1,keepdims=True)
def sm(a,b,x):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def read(f):
 im=bpy.data.images.load(str(f),check_existing=False);W,H=im.size;A=np.empty(W*H*4,np.float32);im.pixels.foreach_get(A);v=A.reshape(H,W,4)[:,:,:3].copy();bpy.data.images.remove(im);return v
def wr(f,A):
 H,W,_=A.shape;im=bpy.data.images.new('actual optical',width=W,height=H,alpha=True,float_buffer=True)
 a=np.concatenate([A.astype(np.float32),np.ones((H,W,1),np.float32)],axis=-1);im.pixels.foreach_set(a.ravel());im.save_render(str(f),scene=sc);bpy.data.images.remove(im)
pos=np.array([d['anchor'] for d in motes]);amp=np.array([d['amplitude'] for d in motes]);hz=np.array([d['cycles'] for d in motes]);offset=np.array([d['phase_rad'] for d in motes]);diam=np.array([d['diameter_m'] for d in motes]);opa=np.array([d['opacity_seed'] for d in motes]);tone=np.array([.70,.61,.47])
def positions(t):return pos+amp*np.sin(2*np.pi*hz*t+offset)
def transport(I,cam,t,ss=3,wrong=False):
 H,W=I.shape[:2];eye=np.array(cam['eye']);fwd=norm(np.array(cam['target'])-eye);right=norm(np.cross(fwd,[0,1,0]));up=norm(np.cross(right,fwd));lens=cam['lens'];center=positions(t);delta=center-eye;Z=delta@fwd;px=(.5+(delta@right)/Z*lens/36.)*W;py=(.5+(delta@up)/Z*lens/36.*W/H)*H
 radius=diam*.5*lens*W/(36.*Z)
 # Actual alpha compositing order for these tiny planar separate billboards.
 J=I.copy();visible=0;blocked=0;pixels=0;all_sub=0;roi=[]
 for k in np.argsort(Z)[::-1]:
  if Z[k]<=.02:continue
  x0=max(0,math.floor(px[k]-radius[k]));x1=min(W,math.ceil(px[k]+radius[k]))
  y0=max(0,math.floor(py[k]-radius[k]));y1=min(H,math.ceil(py[k]+radius[k]))
  if x0>=x1 or y0>=y1:continue
  a0=0.;negative=0.;roi.append((x0,y0,x1,y1))
  for y in range(y0,y1):
   for x in range(x0,x1):
    a=0.
    for suby in range(ss):
     for subx in range(ss):
      X=x+(subx+.5)/ss;Y=y+(suby+.5)/ss
      radial=math.hypot((X-px[k])/radius[k],(Y-py[k])/radius[k])
      if radial>=1:continue
      mask=(1-sm(.23,1.,radial))*(.80-.20*sm(0.,1.,radial));alpha=.34*opa[k]*mask
      if alpha<1e-5:continue
      all_sub+=1
      dr=norm(fwd+((X/W-.5)*36/lens)*right+((Y/H-.5)*36*H/lens/W)*up)
      endpoint=Z[k]/(dr@fwd)
      hit=tree.ray_cast(Vector(eye),Vector(dr),140.)[3]
      if not wrong and hit is not None and hit<endpoint:negative+=alpha;continue
      a+=alpha
    a/=ss*ss
    if a>0.:
     J[y,x]=J[y,x]*(1-a)+tone*a;pixels+=1;a0+=a
  if a0>.004:visible+=1
  if negative>0.001:blocked+=1
 if roi:ro=[min(q[0] for q in roi),min(q[1] for q in roi),max(q[2] for q in roi),max(q[3] for q in roi)]
 else:ro=[0,0,0,0]
 return J,{'phase':t,'visible_motes':visible,'opaque_intersections_rejected':blocked,'visible_pixel_impacts':pixels,'tested_subpixel_samples':all_sub,'roi_bottom_origin':ro}
for n in ['passage','crosslit']:
 cam=m['cameras'][n];ref=root/(n+'.exr');assert sha(ref)==cam['exr_sha256'];I=read(ref);rows=[]
 for i in range(20):
  _,q=transport(I,cam,i/20.,3);rows.append(q)
 # Choose genuine typical source phase with most visible particles; fixed exact pose for all comparisons.
 chosen=max(rows,key=lambda q:q['visible_motes']);phase=chosen['phase'];J,receipt=transport(I,cam,phase,5);bad,neg=transport(I,cam,phase,5,True)
 for tag,v in [('clear',I),('ashfield',J),('wrong-no-depth',bad)]:wr(r/'previews'/(n+'-'+tag+'.png'),v)
 d={'basis':'Actual native original Wicklow room mesh array BVH and existing original texture/light source photograph. Native actual mesh position/dimension/opacity shader evaluated in CPU supersampling. No native GPU framebuffer or antialiasing/performance claim.','actual_reference_sha256':cam['exr_sha256'],'actual_original_opaque_mesh_sha256':sha(root/'actual-opaque-ray-mesh.npz'),'selected_phase':receipt,'all_candidate_phases':rows,'wrong_depth_control':neg,'camera':cam,'source_width_height':[I.shape[1],I.shape[0]]}
 (r/'evidence'/(n+'-actual-optics.json')).write_text(json.dumps(d,indent=2)+'\n')
 print(n,receipt,'wrong',neg,flush=True)
 out=r/'previews'/(n+'-frames');out.mkdir(exist_ok=True)
 for i in range(120):J,_=transport(I,cam,i/120.,3);wr(out/(f'{i:03}.png'),J)
