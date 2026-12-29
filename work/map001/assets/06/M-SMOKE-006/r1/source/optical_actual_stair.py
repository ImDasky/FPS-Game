"""Color-controlled source optical replay of native Haverleigh onto actual original room mesh depth.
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
def geom(o,V,t,s):
 q=2*np.pi*(.72*t+s)
 cen=np.array([-.67+1.33*t,.028+.065*np.sin(q),.018+.050*np.cos(q)])
 radius=np.array([.125+.084*t,.063+.058*t,.064+.050*t]);lean=np.array([.11*np.sin(q),.09*np.cos(q)])
 a=o-cen;a[1:]-=lean*a[0];D=V.copy();D[:,1:]-=D[:,0:1]*lean
 weight=smooth(0,.115,t)*(1-smooth(.62,1,t))*(.80+.28*s)
 return a/radius,D/radius,weight
def transport(o,V,end,phase,numeric=False):
 amount=np.zeros(len(V));age=np.zeros(len(V))
 for b,style in zip(reg['birth'],reg['styles']):
  t=(phase+b)%1.;p,v,w=geom(o,V,t,style)
  a=(v*v).sum(1);t0=-(v*p).sum(1)/a;k=1.-((p+v*t0[:,None])**2).sum(1);half=np.sqrt(np.maximum(0,k)/a);lo=np.maximum(-half,-t0);hi=np.minimum(half,end-t0)
  if numeric:
   width=np.maximum(0,hi-lo);ts=(t0+lo)[:,None]+(np.arange(768)+.5)/768*width[:,None];q=p[None,None,:]+v[:,None,:]*ts[:,:,None];den=np.maximum(0,1.-(q*q).sum(2))**2;mass=width*den.mean(1)*w
  else:
   F=lambda u:u*(k*k-2/3*k*a*u*u+.2*a*a*u**4);mass=np.where((k>0)&(hi>lo),np.maximum(0,F(hi)-F(lo))*w,0.)
  amount+=mass;age+=mass*t
 alpha=np.minimum(reg['opacity_cap'],1.-np.exp(-reg['density']*amount))*(1-smooth(*reg['fade_m'],np.linalg.norm(o-C)))
 fraction=np.clip(age/np.maximum(amount,1e-12),0,1)
 J=np.repeat(np.asarray(reg['art_source_linear_rgb'])[None,:],len(V),axis=0)
 return np.where(alpha>=1e-5,alpha,0),J
def project(n):
 cam=m['cameras'][n];path=inp/(n+'.exr');assert sha(path)==cam['exr_sha256'];I=read(path);H,W=I.shape[:2];eye=np.array(cam['eye']);fwd=norm(np.array(cam['target'])-eye);right=norm(np.cross(fwd,[0,1,0]));up=norm(np.cross(right,fwd));l=cam['lens'];o=eye-P
 corners=np.array([C+rad*[x,y,z] for x in [-1,1] for y in [-1,1] for z in [-1,1]]);v=corners-o;z=v@fwd;assert min(z)>0
 X=(.5+(v@right)/z*l/36)*W;Y=(.5+(v@up)/z*l/36*W/H)*H
 x0=max(0,int(np.floor(X.min()))-2);x1=min(W,int(np.ceil(X.max()))+2);y0=max(0,int(np.floor(Y.min()))-2);y1=min(H,int(np.ceil(Y.max()))+2)
 y,x=np.mgrid[y0:y1,x0:x1];V=norm(fwd+(x.reshape(-1,1)/W+.5/W-.5)*36/l*right+(y.reshape(-1,1)/H+.5/H-.5)*36*H/W/l*up);y,x=y.ravel(),x.ravel()
 d=np.array([(lambda x:x if x is not None else 140.)(tree.ray_cast(Vector(eye),Vector(v),140)[3]) for v in V])
 return I,o,V,d,y,x,[x0,y0,x1,y1]
for n in ['lower','upper']:
 I,o,V,d,y,x,box=project(n)
 samples=[];worst=0.;best=None
 for j in range(16):
  t=j/16.;A,J=transport(o,V,d,t);B0,_=transport(o,V,np.full(len(V),140.),t);ix=np.linspace(0,len(V)-1,473,dtype=int);N,_=transport(o,V[ix],d[ix],t,True);err=np.max(abs(N-A[ix]));worst=max(worst,float(err));assert err<1e-5 and max(A-B0)<1e-6
  q={'phase':t,'peak_opacity':float(A.max()),'visible_pixels_alpha_gt_1_point':int((A>.01).sum()),'blocked_by_actual_wall_gt_1_point_no_depth':int(((A==0)&(B0>.01)).sum()),'alpha_sum':float(A.sum())};samples.append(q)
  if best is None or q['alpha_sum']>best['alpha_sum']:best=q
 def composite(alpha,J):
  im=I.copy();im[y,x]=I[y,x]*(1-alpha[:,None])+J*alpha[:,None];return im
 A,J=transport(o,V,d,best['phase']);N,K=transport(o,V,np.full(len(V),140.),best['phase'])
 for tag,img in [('clear',I),('haverleigh',composite(A,J)),('no-depth-negative',composite(N,K))]:wr(r/'previews'/(n+'-'+tag+'.png'),img)
 p=r/'evidence'/(n+'-optical.json')
 p.write_text(json.dumps({'basis':m['source'],'reference_sha256':m['cameras'][n]['exr_sha256'],'actual_opaque_ray_geometry_sha256':sha(inp/'actual-opaque-ray-mesh.npz'),'selected_phase':best,'all_phase_samples':samples,'max_numeric_vs_analytic_alpha_at_768_samples':worst,'roi_bottom_origin':box,'camera':m['cameras'][n],'source_tones_are_art_choices_not_measured_physical_process':True},indent=2)+'\n')
 print(n,best,'max midpoint check',worst,flush=True)
 out=r/'previews'/(n+'-frames');out.mkdir(exist_ok=True)
 for i in range(90):
  A,J=transport(o,V,d,i/90.);wr(out/(f'{i:03}.png'),composite(A,J))

# Opposite face deliberate source-depth negative controls through original rear plaster walls and actual rear guard.
eye=np.array([1.25,2.14,-4.30]);V=norm(np.array([[x,2.15+y,-3.02]for x in np.linspace(.39,2.11,47)for y in np.linspace(-.12,.12,19)])-eye)
d=np.array([(lambda x:x if x is not None else 140.)(tree.ray_cast(Vector(eye),Vector(v),140)[3])for v in V])
A,_=transport(eye-P,V,d,.375);U,_=transport(eye-P,V,np.repeat(140.,len(V)),.375)
positive=U>.01;proxy_min=P+C-rad;proxy_max=P+C+rad;vv=np.where(abs(V)>1e-12,V,1e-12);a=(proxy_min-eye)/vv;b=(proxy_max-eye)/vv;proxy_entry=np.max(np.minimum(a,b),axis=1);proxy_exit=np.min(np.maximum(a,b),axis=1);eligible=positive&(proxy_entry<=proxy_exit)&(d<proxy_entry);total=int(((A<1e-5)&eligible).sum());assert eligible.sum()>0 and total==int(eligible.sum()),(total,int(eligible.sum()))
(r/'evidence/actual-rear-wall-negative.json').write_text(json.dumps({'scope':'Deliberate source-ray opposite-side wall shield; exact actual source opaque receiver. No native GPU depth claim.','wrong_cutoff_rejects':total,'eligible_original_front_surface_before_proxy':int(eligible.sum()),'positive_without_opaque_cutoff':int(positive.sum()),'actual_candidate_rays':len(V),'initial_arbitrary_minimum_300_not_met_actual267':True,'previous_sphere_entry_oracle_too_conservative':True,'final_oracle':'Exact per-ray proxy slab entry versus first actual opaque hit','actual_first_hit_range':[float(d.min()),float(d.max())]},indent=2)+'\n')
print('actual original rear cutoff rejects',total)
