"""Exact native planar source card UV/art replay against actual original opaque/glass ray depth.
All imagery is the real source fixture reference, not a Godot hardware screenshot.
Purely decorative fictional artwork, no physical emission/combustion simulation."""
from pathlib import Path
import json,sys,math,hashlib
import numpy as np,bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
r=Path(__file__).resolve().parents[1]
inp,old=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:])
m=json.loads((inp/'reference.json').read_text());reg=json.loads((r/'source/registration.json').read_text())
cardw=json.loads((r/'tests/native-card-witness-primary.json').read_text())['source_native_quad_meshes']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(old)==m['original_opaque_ray_sha256'] and sha(inp/'actual-glass-ray-mesh.npz')==m['actual_glass_ray_sha256']
B=np.load(old);tree=BVHTree.FromPolygons(B['verts'].tolist(),B['faces'].tolist(),all_triangles=True)
G=np.load(inp/'actual-glass-ray-mesh.npz');glass=BVHTree.FromPolygons(G['verts'].tolist(),G['faces'].tolist(),all_triangles=True)
cards=[]
for i,c in enumerate(cardw):
 v=np.array(c['actual_global_vertices']);uv=np.array(c['actual_uv0']);idx=np.array(c['actual_indices']);assert v.shape==(4,3) and uv.shape==(4,2) and idx.shape==(6,)
 lo=v.min(0);hi=v.max(0);assert hi[2]==lo[2] and np.allclose((v[:,0]-lo[0])/(hi[0]-lo[0]),uv[:,0]) and np.allclose((v[:,1]-lo[1])/(hi[1]-lo[1]),1-uv[:,1])
 cards.append({'role':float(i),'lo':lo,'hi':hi,'vertices':v})
def norm(x):return x/np.linalg.norm(x,axis=-1,keepdims=True)
def smooth(a,b,x):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
sc=bpy.context.scene;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=math.log2(3.)
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_depth='8';sc.render.image_settings.color_mode='RGB'
def read(path):
 im=bpy.data.images.load(str(path),check_existing=False);W,H=im.size;v=np.empty(W*H*4,np.float32);im.pixels.foreach_get(v);a=v.reshape(H,W,4)[:,:,:3].copy();bpy.data.images.remove(im);return a
def wr(p,I):
 H,W,_=I.shape;im=bpy.data.images.new('Actual source linear replay',width=W,height=H,alpha=True,float_buffer=True);pixels=np.concatenate([I.astype(np.float32),np.ones((H,W,1),np.float32)],axis=2);im.pixels.foreach_set(pixels.ravel());im.save_render(str(p),scene=sc);bpy.data.images.remove(im)
def kernel(x,y,dist,role,t,strength=1.,cap=.60):
 w=2*np.pi*(t%1.);pr=role*2.43
 axis=.49+.089*np.sin(w+pr)+.043*np.sin(3*w+pr)+.078*np.sin(2.7*y+.56*np.sin(w)+pr)
 width=.43+.029*np.cos(2*w+pr)+.028*np.sin(4.2*y+pr)
 feather=1-smooth(.25,1.,abs(x-axis)/width)
 base=smooth(.01,.16,y);top=1-smooth(.67+.037*np.sin(2*w+pr),.96,y)
 border=smooth(.024,.11,x)*(1-smooth(.89,.976,x))*smooth(.018,.10,y)*(1-smooth(.90,.982,y))
 soft=feather*base*top*border
 pulse=.68+.15*np.sin(2*w+.41+pr)+.10*np.sin(5*w+pr)+.065*np.cos(7*w-.33+pr)
 core=np.clip((1-smooth(.08,.73,abs(x-axis)/width))*(1-smooth(.28,.83,y)),0,1)
 frac=core*(1-.58*role);A=np.minimum(cap,np.maximum(0.,strength*soft*pulse*(1-.35*role)))
 fm=reg['fade_m'];A*=smooth(fm[0],fm[1],dist)*(1-smooth(fm[2],fm[3],dist))
 shade=np.asarray(reg['dark_art_linear_rgb'])[None,:]+frac[:,None]*(np.asarray(reg['warm_art_linear_rgb'])-np.asarray(reg['dark_art_linear_rgb']))[None,:]
 return np.where(A>=1e-5,A,0.),shade
def scalar_kernel(x,y,d,role,t):
 def S(a,b,v):
  k=max(0.,min(1.,(v-a)/(b-a)));return k*k*(3.-2.*k)
 w=math.tau*(t%1.);p=role*2.43;axis=.49+.089*math.sin(w+p)+.043*math.sin(3*w+p)+.078*math.sin(2.7*y+.56*math.sin(w)+p);z=.43+.029*math.cos(2*w+p)+.028*math.sin(4.2*y+p)
 feather=1-S(.25,1.,abs(x-axis)/z);base=S(.01,.16,y);top=1-S(.67+.037*math.sin(2*w+p),.96,y)
 border=S(.024,.11,x)*(1-S(.89,.976,x))*S(.018,.10,y)*(1-S(.90,.982,y));pulse=.68+.15*math.sin(2*w+.41+p)+.10*math.sin(5*w+p)+.065*math.cos(7*w-.33+p)
 A=min(.60,max(0.,feather*base*top*border*pulse*(1-.35*role)))*S(16,24,d)*(1-S(58,74,d))
 return 0 if A<1e-5 else A
errs=[];ncheck=0
for role in [0.,1.]:
 for t in np.arange(0,1,.125):
  xy=np.array([[x,y] for x in np.linspace(0,1,19) for y in np.linspace(0,1,23)]);d=np.linspace(8,83,len(xy));A,_=kernel(xy[:,0],xy[:,1],d,role,t);B=np.array([scalar_kernel(x,y,z,role,t)for (x,y),z in zip(xy,d)])
  errs.append(float(np.abs(A-B).max()));ncheck+=len(A);assert A.min()>=0 and A.max()<=.60 and np.isfinite(A).all()
assert max(errs)<1e-12
(r/'evidence/art-kernel-reference.json').write_text(json.dumps({'analytic_scalar_vector_test_samples':ncheck,'maximum_alpha_error':max(errs),'scope':'Native shader-aligned source art calculation. No actual GPU instruction/renderer performance, not physical simulation.'},indent=2)+'\n')
def make_grid(n,card,I):
 cam=m['cameras'][n];H,W=I.shape[:2];eye=np.array(cam['eye']);fwd=norm(np.array(cam['target'])-eye);right=norm(np.cross(fwd,[0,1,0]));up=norm(np.cross(right,fwd));l=cam['lens'];v=card['vertices']-eye;z=v@fwd;assert min(z)>0
 X=(.5+(v@right)/z*l/36)*W;Y=(.5+(v@up)/z*l/36*W/H)*H
 x0=max(0,int(np.floor(X.min()))-2);x1=min(W,int(np.ceil(X.max()))+2);y0=max(0,int(np.floor(Y.min()))-2);y1=min(H,int(np.ceil(Y.max()))+2)
 y,x=np.mgrid[y0:y1,x0:x1];V=norm(fwd+(x.reshape(-1,1)/W+.5/W-.5)*36/l*right+(y.reshape(-1,1)/H+.5/H-.5)*36*H/W/l*up);y,x=y.ravel(),x.ravel()
 lo,hi=card['lo'],card['hi'];t=(lo[2]-eye[2])/V[:,2];P=eye+V*t[:,None]
 mu=(P[:,0]-lo[0])/(hi[0]-lo[0]);nu=(P[:,1]-lo[1])/(hi[1]-lo[1]);inside=(t>0)&(mu>=0)&(mu<=1)&(nu>=0)&(nu<=1)
 D=np.array([(lambda a:a if a is not None else 200.)(tree.ray_cast(Vector(eye),Vector(v),200)[3])for v in V])
 T=np.ones(len(V));foreground=np.zeros(len(V),bool)
 for j,v in enumerate(V):
  pos,no,k,tt=glass.ray_cast(Vector(eye),Vector(v),200)
  if inside[j] and pos is not None and tt<t[j]:
   F=.04+.96*(1-abs(np.dot(np.asarray(no),v)))**5;T[j]=(.989*(1-F))**2;foreground[j]=True
 return {'x':x,'y':y,'mu':mu,'nu':nu,'t':t,'inside':inside,'occluded':D<t,'glass':foreground,'transmission':T,'rect':[x0,y0,x1,y1],'role':card['role'],'eye':eye,'rays':V}
def render_view(I,grids,phase,disabled=False,no_depth=False):
 out=I.copy();stats=[];support=[]
 for g in grids:
  A,J=kernel(g['mu'],g['nu'],g['t'],g['role'],phase,strength=0. if disabled else 1.)
  A=np.where(g['inside'],A,0.);U=A.copy()
  if not no_depth:A=np.where(g['occluded'],0.,A)
  A*=g['transmission']
  y,x=g['y'],g['x'];out[y,x]=out[y,x]*(1-A[:,None])+J*A[:,None];stats.append({'visible_alpha_gt_1_point':int((A>.01).sum()),'peak_alpha':float(A.max()),'actual_opaque_blocked':int((g['occluded']&(U>.01)).sum()),'actual_glass_support':int((g['glass']&(A>1e-5)).sum()),'actual_visible_support':int((A>1e-5).sum()),'alpha_sum':float(A.sum())})
 return out,stats
for n in ['street','detail']:
 p=inp/(n+'.exr');assert sha(p)==m['cameras'][n]['exr_sha256'];I=read(p);grids=[make_grid(n,c,I) for c in cards]
 phases=[];best=None
 for j in range(32):
  phase=j/32;_,stats=render_view(I,grids,phase)
  q={'phase':phase,'card_stats':stats,'alpha_sum':sum(a['alpha_sum']for a in stats)};phases.append(q)
  if best is None or q['alpha_sum']>best['alpha_sum']:best=q
 active,_=render_view(I,grids,best['phase']);off,_=render_view(I,grids,best['phase'],disabled=True);behind,_=render_view(I,grids,best['phase'],no_depth=True)
 assert np.array_equal(I,off),'Disabled source must exactly match original clear view'
 for tag,im in [('clear',I),('active',active),('disabled',off),('no-opaque-depth-control',behind)]:wr(r/'previews'/(n+'-'+tag+'.png'),im)
 rects=[g['rect']for g in grids];roi=[min(g[0]for g in rects),min(g[1]for g in rects),max(g[2]for g in rects),max(g[3]for g in rects)]
 d={'scope':m['source'],'reference_exr_sha256':sha(p),'actual_original_opaque_ray_sha256':sha(old),'actual_original_glass_ray_sha256':sha(inp/'actual-glass-ray-mesh.npz'),'camera':m['cameras'][n],'native_card_source_witness_sha256':sha(r/'tests/native-card-witness-primary.json'),'selected_phase':best,'all_phase_samples':phases,'roi_bottom_origin':roi,'disabled_source_exact_array_equal':True,'native_gpu_and_transparent_sorting_unverified':True}
 (r/'evidence'/(n+'-optical.json')).write_text(json.dumps(d,indent=2)+'\n')
 print(n,best,'ROI',roi,flush=True)
 frames=r/'previews'/(n+'-frames');frames.mkdir(exist_ok=True)
 for k in range(70):
  out,_=render_view(I,grids,k/70.);wr(frames/(f'{k:03}.png'),out)
# Actual deliberate distant off-axis opaque receiver cutoff: evaluate true original source mesh,
# not a synthetic plate. Only rays with positive no-depth source contribution and actual earlier hit are eligible.
neg=[]
for eye in [np.array([-31.,4.7,-9.]),np.array([28.,4.7,-8.]),np.array([-44.,4.8,-2.])]:
 for card in cards:
  lo,hi=card['lo'],card['hi'];UV=np.array([[x,y]for x in np.linspace(.03,.97,29)for y in np.linspace(.03,.97,33)])
  targets=np.column_stack([lo[0]+UV[:,0]*(hi[0]-lo[0]),lo[1]+UV[:,1]*(hi[1]-lo[1]),np.repeat(lo[2],len(UV))]);V=norm(targets-eye);t=np.linalg.norm(targets-eye,axis=1);D=np.array([(lambda a:a if a is not None else 200.)(tree.ray_cast(Vector(eye),Vector(v),200)[3])for v in V])
  A,_=kernel(UV[:,0],UV[:,1],t,card['role'],.375);eligible=(A>.01)&(D<t);masked=np.where(D<t,0,A);reject=(eligible&(masked==0))
  assert int(eligible.sum())==int(reject.sum());neg.append({'eye':eye.tolist(),'role':card['role'],'candidate_rays':len(UV),'positive_without_cutoff':int((A>.01).sum()),'earlier_original_surface_positive_eligible':int(eligible.sum()),'actual_rejections':int(reject.sum())})
total=sum(x['actual_rejections']for x in neg);assert total>0,total
(r/'evidence/actual-opaque-receiver-negative.json').write_text(json.dumps({'scope':'True original receiver mesh first-hit before actual native card plane, deliberate shifted distant views; source CPU only. No native GPU/sort claim.','eligible_and_rejected':total,'cases':neg},indent=2)+'\n')
print('actual opaque control',total,flush=True)
