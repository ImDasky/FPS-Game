"""One-shot purely decorative hand-authored art source replay over exact retained raw scene frames.
Only an optical approximation to the native shader using actual original source mesh depth.
No actual destructive mechanism or real-world particle simulation; no hardware Godot pixels."""
from pathlib import Path
import json,sys,math,hashlib,numpy as np,bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
r=Path(__file__).resolve().parents[1];inp=Path(sys.argv[sys.argv.index('--')+1]).resolve()
m=json.loads((inp/'reference.json').read_text());reg=json.loads((r/'source/registration.json').read_text());lock=json.loads((r/'source/original-host-custody.json').read_text())['retained_actual_optical_reference_files']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for name,row in lock.items():p=inp/name;assert p.stat().st_size==row['bytes'] and sha(p)==row['sha256']
B=np.load(inp/'actual-opaque-ray-mesh.npz');tree=BVHTree.FromPolygons(B['verts'].tolist(),B['faces'].tolist(),all_triangles=True)
P=np.asarray(reg['pivot_xyz_m']);C=np.asarray(reg['proxy_center_local_m']);rad=np.asarray(reg['proxy_size_m'])/2.
witness=json.loads((r/'tests/native-proxy-primary.json').read_text());verts=np.asarray(witness['actual_native_proxy_vertices']);assert np.allclose(verts.min(0),P+C-rad,atol=1e-6) and np.allclose(verts.max(0),P+C+rad,atol=1e-6)
def norm(v):return v/np.linalg.norm(v,axis=-1,keepdims=True)
def smooth(a,b,x):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
sc=bpy.context.scene;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=0.
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_depth='8';sc.render.image_settings.color_mode='RGB'
def read(p):
 im=bpy.data.images.load(str(p),check_existing=False);W,H=im.size;v=np.empty(W*H*4,np.float32);im.pixels.foreach_get(v);a=v.reshape(H,W,4)[:,:,:3].copy();bpy.data.images.remove(im);return a
def wr(p,I):
 H,W,_=I.shape;im=bpy.data.images.new('Actual original source linear replay',width=W,height=H,alpha=True,float_buffer=True);arr=np.concatenate([I.astype(np.float32),np.ones((H,W,1),np.float32)],axis=2);im.pixels.foreach_set(arr.ravel());im.save_render(str(p),scene=sc);bpy.data.images.remove(im)
def geom(o,V,t,f):
 s=f['seed'];e=smooth(0,.77,t);wave=2*np.pi*(.76*t+s)
 cen=(1-e)*np.asarray(f['start'])+e*np.asarray(f['end'])+np.array([.017*np.sin(wave),.016*np.cos(wave+.4),.019*np.sin(wave+.8)])*np.sin(np.pi*t)
 rr=(1-e)*np.asarray(f['r0'])+e*np.asarray(f['r1']);lean=np.array([.095*np.sin(wave),.075*np.cos(wave)])
 a=o-cen;a[[0,2]]-=lean*a[1];D=V.copy();D[:,[0,2]]-=D[:,1:2]*lean
 w=smooth(.018+.025*s,.190+.030*s,t)*(1-smooth(.52+.055*s,1,t))*f['weight']
 return a/rr,D/rr,w
def transport(o,V,end,t,numeric=False,disabled=False):
 amount=np.zeros(len(V));tone=np.zeros(len(V));t=float(np.clip(t,0,1))
 for f in reg['fields']:
  a,v,w=geom(o,V,t,f)
  k=(v*v).sum(1);t0=-(v*a).sum(1)/k;c=1.-((a+v*t0[:,None])**2).sum(1);half=np.sqrt(np.maximum(0,c)/k);lo=np.maximum(-half,-t0);hi=np.minimum(half,end-t0)
  if numeric:
   width=np.maximum(0,hi-lo);u=(t0+lo)[:,None]+(np.arange(768)+.5)/768*width[:,None];q=a[None,None,:]+v[:,None,:]*u[:,:,None];den=np.maximum(0,1.-(q*q).sum(2))**2;mass=width*den.mean(1)*w
  else:
   F=lambda z:z*(c*c-2/3*c*k*z*z+.2*k*k*z**4)
   mass=np.where((c>0)&(hi>lo),np.maximum(0,F(hi)-F(lo))*w,0.)
  amount+=mass;tone+=mass*np.clip(f['end'][1]/.50,0,1)
 strength=0. if disabled else reg['visual_strength'];alpha=reg['opacity_cap']*(1.-np.exp(-strength*amount/max(reg['opacity_cap'],1e-5)))*(1.-smooth(*reg['fade_m'],np.linalg.norm(o-C)))
 tint=np.clip(tone/np.maximum(amount,1e-12),0.,1.);J=np.asarray(reg['low_art_linear_rgb'])[None,:]+tint[:,None]*(np.asarray(reg['pale_art_linear_rgb'])-np.asarray(reg['low_art_linear_rgb']))[None,:]
 return np.where(alpha>=1e-5,alpha,0.),J
def project(n):
 cam=m['cameras'][n];I=read(inp/(n+'.exr'));H,W=I.shape[:2];eye=np.array(cam['eye']);fwd=norm(np.array(cam['target'])-eye);right=norm(np.cross(fwd,[0,1,0]));up=norm(np.cross(right,fwd));l=cam['lens'];v=verts-eye;z=v@fwd;assert min(z)>0
 X=(.5+(v@right)/z*l/36)*W;Y=(.5+(v@up)/z*l/36*W/H)*H
 x0=max(0,int(np.floor(X.min()))-2);x1=min(W,int(np.ceil(X.max()))+2);y0=max(0,int(np.floor(Y.min()))-2);y1=min(H,int(np.ceil(Y.max()))+2)
 y,x=np.mgrid[y0:y1,x0:x1];V=norm(fwd+(x.reshape(-1,1)/W+.5/W-.5)*36/l*right+(y.reshape(-1,1)/H+.5/H-.5)*36*H/W/l*up)
 y,x=y.ravel(),x.ravel();d=np.array([(lambda h:h if h is not None else 140.)(tree.ray_cast(Vector(eye),Vector(v),140)[3]) for v in V])
 return I,eye-P,V,d,y,x,[x0,y0,x1,y1]
for name in ['street','side']:
 I,o,V,d,y,x,box=project(name);samples=[];best=None;worst=0.
 for j in range(25):
  t=j/24.;A,J=transport(o,V,d,t);U,_=transport(o,V,np.repeat(140.,len(V)),t)
  ix=np.linspace(0,len(V)-1,337,dtype=int);N,_=transport(o,V[ix],d[ix],t,True)
  err=float(np.max(abs(N-A[ix])));worst=max(worst,err);assert err<1e-5 and max(A-U)<1e-6
  q={'artist_pose':t,'peak_opacity':float(A.max()),'visible_pixels_alpha_gt_1_point':int((A>.01).sum()),'actual_opaque_blocked_without_depth':int(((A==0)&(U>.01)).sum()),'alpha_sum':float(A.sum())};samples.append(q)
  if best is None or q['alpha_sum']>best['alpha_sum']:best=q
 def composite(A,J):
  im=I.copy();im[y,x]=I[y,x]*(1-A[:,None])+J*A[:,None];return im
 A,J=transport(o,V,d,best['artist_pose']);N,K=transport(o,V,np.repeat(140.,len(V)),best['artist_pose']);D,E=transport(o,V,d,best['artist_pose'],disabled=True)
 z,_=transport(o,V,d,0.);e,_=transport(o,V,d,1.)
 off=composite(D,E);assert np.array_equal(I,off) and not z.any() and not e.any(),'Off/start/end must match unmodified scene'
 for tag,im in [('clear',I),('active',composite(A,J)),('disabled',off),('no-depth-negative',composite(N,K))]:wr(r/'previews'/(name+'-'+tag+'.png'),im)
 # A separate actual early and late source transition record, no alternative scene or replacement pixels.
 for tag,phase in [('early',.2),('late',.77)]:
  a,b=transport(o,V,d,phase);wr(r/'previews'/(name+'-'+tag+'.png'),composite(a,b))
 (r/'evidence'/(name+'-optical.json')).write_text(json.dumps({'source_basis':m['source'],'retained_reference_exr_sha256':sha(inp/(name+'.exr')),'retained_actual_opaque_ray_sha256':sha(inp/'actual-opaque-ray-mesh.npz'),'actual_source_proxy_witness_sha256':sha(r/'tests/native-proxy-primary.json'),'selected_pose':best,'all_poses':samples,'max_midpoint_768_sample_alpha_error':worst,'roi_bottom_origin':box,'camera':m['cameras'][name],'clear_disabled_exact_array_equal':True,'start_and_end_exact_clear_alpha':True,'not_native_gpu_or_real_process_simulation':True},indent=2)+'\n')
 print(name,best,'max numeric error',worst,flush=True)
 frames=r/'previews'/(name+'-frames');frames.mkdir(exist_ok=True)
 for j in range(38):
  a,b=transport(o,V,d,j/37.);wr(frames/(f'{j:03}.png'),composite(a,b))
# Actual opposite-side source surface controls; true original physical pavement or facade,
# only candidates with actual opaque hit before the actual native visual proxy and positive no-depth contribution qualify.
negative=[]
for mode in ['below-original-pavement','behind-original-facade']:
 if mode=='below-original-pavement':
  eye=np.array([1.05,-.42,1.04]);T=np.array([[x,.29,z] for x in np.linspace(.44,1.85,41) for z in np.linspace(.68,1.46,37)])
 else:
  eye=np.array([.58,.30,-.56]);T=np.array([[x,y,1.0]for x in np.linspace(.38,1.92,43)for y in np.linspace(.08,.40,31)])
 V=norm(T-eye);D=np.array([(lambda h:h if h is not None else 140.)(tree.ray_cast(Vector(eye),Vector(v),140)[3]) for v in V])
 A,_=transport(eye-P,V,D,.45);U,_=transport(eye-P,V,np.repeat(140.,len(V)),.45)
 vv=np.where(abs(V)>1e-12,V,1e-12);a=(P+C-rad-eye)/vv;b=(P+C+rad-eye)/vv;entry=np.max(np.minimum(a,b),axis=1);exit=np.min(np.maximum(a,b),axis=1)
 positive=U>.01;eligible=positive&(entry<=exit)&(D<entry);rejected=(eligible&(A<1e-5));assert int(rejected.sum())==int(eligible.sum())and eligible.sum()>0,(mode,int(eligible.sum()),int(rejected.sum()))
 negative.append({'mode':mode,'actual_candidate_rays':len(V),'positive_without_cutoff':int(positive.sum()),'actual_first_surface_before_proxy_eligible':int(eligible.sum()),'actual_rejected':int(rejected.sum()),'actual_first_hit_range_m':[float(D.min()),float(D.max())]})
(r/'evidence/actual_original_receiver_negative.json').write_text(json.dumps({'scope':'Actual retained original opaque source mesh, opposite-side deliberate source-art cutoff controls using actual native proxy box. No actual native GPU or real-world process.','cases':negative,'eligible_and_rejected':sum(a['actual_rejected']for a in negative)},indent=2)+'\n');print('actual source opaque controls',negative,flush=True)
