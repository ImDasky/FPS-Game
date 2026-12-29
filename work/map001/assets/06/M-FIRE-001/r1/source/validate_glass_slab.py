"""Color-controlled source optical replay of native Fensholm onto actual original room mesh depth.
Run Blender after render_room.py, never re-light pixels manually. No actual Godot shader screenshot."""
import json,sys,math,hashlib
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
r=Path(__file__).resolve().parents[1];inp=Path(sys.argv[sys.argv.index('--')+1]).resolve()
m=json.loads((inp/'reference.json').read_text());reg=json.loads((r/'source/registration.json').read_text())
B=np.load(inp/'actual-opaque-ray-mesh.npz');tree=BVHTree.FromPolygons(B['verts'].tolist(),B['faces'].tolist(),all_triangles=True)
G=np.load(inp/'actual-glass-ray-mesh.npz');glass=BVHTree.FromPolygons(G['verts'].tolist(),G['faces'].tolist(),all_triangles=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def norm(x):return x/np.linalg.norm(x,axis=-1,keepdims=True)
def smooth(a,b,s):
 t=np.clip((s-a)/(b-a),0,1);return t*t*(3-2*t)
C=np.asarray(reg['proxy_center_local_m']);rad=np.asarray(reg['proxy_size_m'])/2;P=np.asarray(reg['pivot_xyz_m'])
sc=bpy.context.scene;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=0.
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_depth='8';sc.render.image_settings.color_mode='RGB'
def read(p):
 im=bpy.data.images.load(str(p),check_existing=False);W,H=im.size;v=np.empty(W*H*4,np.float32);im.pixels.foreach_get(v);a=v.reshape(H,W,4)[:,:,:3].copy();bpy.data.images.remove(im);return a
def wr(p,I):
 H,W,_=I.shape;im=bpy.data.images.new('linear source',width=W,height=H,alpha=True,float_buffer=True);px=np.concatenate([I.astype(np.float32),np.ones((H,W,1),np.float32)],axis=2);im.pixels.foreach_set(px.ravel());im.save_render(str(p),scene=sc);bpy.data.images.remove(im)
def geom(o,V,t,i,f):
 seed=f[6];q=2*np.pi*(t+seed);hi=i/6.
 cen=np.array(f[:3])+[(.006+.022*hi)*np.sin(q*3.),.013*np.cos(q*2.),.010*np.sin(q*2.)]
 radius=np.array(f[3:6])*[.9+.1*np.cos(q*2.),.89+.11*np.sin(q*3.),.86+.14*np.cos(q)]
 lean=np.array([.14*np.sin(q),.10*np.cos(q)])
 a=o-cen;a[[0,2]]-=lean*a[1];D=V.copy();D[:,[0,2]]-=D[:,1:2]*lean
 return a/radius,D/radius,.67+.33*np.cos(q*2.)
def transport(o,V,end,phase,numeric=False):
 amount=np.zeros(len(V));core=np.zeros(len(V))
 for i,f in enumerate(reg['fields']):
  p,v,w=geom(o,V,phase,i,f)
  a=(v*v).sum(1);t0=-(v*p).sum(1)/a;k=1.-((p+v*t0[:,None])**2).sum(1);half=np.sqrt(np.maximum(0,k)/a);lo=np.maximum(-half,-t0);hi=np.minimum(half,end-t0)
  if numeric:
   width=np.maximum(0,hi-lo);ts=(t0+lo)[:,None]+(np.arange(768)+.5)/768*width[:,None];q=p[None,None,:]+v[:,None,:]*ts[:,:,None];den=np.maximum(0,1.-(q*q).sum(2))**2;mass=width*den.mean(1)*w
  else:
   F=lambda u:u*(k*k-2/3*k*a*u*u+.2*a*a*u**4);mass=np.where((k>0)&(hi>lo),np.maximum(0,F(hi)-F(lo))*w,0.)
  amount+=mass;core+=mass*(1.-i/6.)
 alpha=np.minimum(reg['opacity_cap'],1.-np.exp(-reg['density']*amount))*(1-smooth(*reg['fade_m'],np.linalg.norm(o-C)))
 frac=np.clip(core/np.maximum(amount,1e-12),0,1);J=np.asarray(reg['outer_art_linear_rgb'])+frac[:,None]*(np.asarray(reg['core_art_linear_rgb'])-np.asarray(reg['outer_art_linear_rgb']))
 return np.where(alpha>=1e-5,alpha,0),J
def project(n):
 cam=m['cameras'][n];path=inp/(n+'.exr');assert sha(path)==cam['exr_sha256'];I=read(path);H,W=I.shape[:2];eye=np.array(cam['eye']);fwd=norm(np.array(cam['target'])-eye);right=norm(np.cross(fwd,[0,1,0]));up=norm(np.cross(right,fwd));l=cam['lens'];o=eye-P
 corners=np.array([C+rad*[x,y,z] for x in [-1,1] for y in [-1,1] for z in [-1,1]]);v=corners-o;z=v@fwd;assert min(z)>0
 X=(.5+(v@right)/z*l/36)*W;Y=(.5+(v@up)/z*l/36*W/H)*H
 x0=max(0,int(np.floor(X.min()))-2);x1=min(W,int(np.ceil(X.max()))+2);y0=max(0,int(np.floor(Y.min()))-2);y1=min(H,int(np.ceil(Y.max()))+2)
 y,x=np.mgrid[y0:y1,x0:x1];V=norm(fwd+(x.reshape(-1,1)/W+.5/W-.5)*36/l*right+(y.reshape(-1,1)/H+.5/H-.5)*36*H/W/l*up);y,x=y.ravel(),x.ravel()
 d=np.array([(lambda x:x if x is not None else 140.)(tree.ray_cast(Vector(eye),Vector(v),140)[3]) for v in V])
 # CPU source-only foreground pane transmission from actual native pane hit geometry.
 # Native opaque depth and transparent compositor ordering are distinct and remain unverified.
 T=np.ones(len(V));near=float(np.linalg.norm(o-C)-np.linalg.norm(rad));ng=0
 for j,v in enumerate(V):
  pos,no,k,t=glass.ray_cast(Vector(eye),Vector(v),140)
  if pos is not None and t<near:
   F=.04+.96*(1-abs(np.dot(np.asarray(no),v)))**5;T[j]=(.989*(1-F))**2;ng+=1
 return I,o,V,d,y,x,[x0,y0,x1,y1],T,ng

results={}
for n in ['street','interior']:
 I,o,V,d,y,x,box,T,ng=project(n);eye=o+P;cam=m['cameras'][n];a=(P+C-rad-eye)/np.where(abs(V)>1e-12,V,1e-12);b=(P+C+rad-eye)/np.where(abs(V)>1e-12,V,1e-12)
 entry=np.max(np.minimum(a,b),axis=1);exit=np.min(np.maximum(a,b),axis=1);actual=np.zeros(len(V),bool)
 for j,v in enumerate(V):
  pos,normal,k,rayt=glass.ray_cast(Vector(eye),Vector(v),140)
  actual[j]=bool(pos is not None and entry[j]<=exit[j] and rayt<entry[j])
 active=np.zeros(len(V),bool)
 for t in range(16):
  A,_=transport(o,V,d,t/16.);active|=A>1e-5
 prev=T<.99999;changed=np.logical_xor(actual,prev)&active
 results[n]={'actual_support_rays':int(active.sum()),'actual_foreground_glass_on_support':int((actual&active).sum()),'conservative_foreground_mismatch_on_support':int(changed.sum()),'all_exact_foreground_glass_on_proxy':int(actual.sum())}
 print(n,results[n],flush=True)
(r/'evidence/actual-glass-slab-readback.json').write_text(json.dumps({'scope':'Actual native pane surface first hit versus exact per-ray proxy slab entry; source CPU only. Native transparent sort/pixels unknown.','views':results},indent=2)+'\n')
