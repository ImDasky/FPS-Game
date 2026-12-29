"""Exact authored shader density and weighted scene-linear source on immutable Cycles RGB + original BVH depth.
Offline replay, NO Godot framebuffer, NO native visual or performance certification.
blender -b -t 2 -P thisfile -- original-inputs original-street
"""
import sys,runpy,json,hashlib,math,os
from pathlib import Path
import numpy as np
from mathutils import Vector
r=Path(__file__).resolve().parents[1];stockR=r.parent.parent/'M-HAZE-002'
args=sys.argv[sys.argv.index('--')+1:];inp,street=map(lambda s:Path(s).resolve(),args[:2])
sys.argv=['blender','--',str(inp),str(street),'init-only'];S=runpy.run_path(str(stockR/'r1/source/optical_replay.py'))
S['wr'].__globals__['out']=r/'previews'
norm=S['norm'];sha=S['sha'];sm=S['smooth'];wr=S['wr'];tree=S['opaquetree'];linear=S['linear']
reg=json.loads((r/'source/registered-recovery.json').read_text())
knots=np.asarray(json.loads((r/'evidence/primary-native.json').read_text())['native_readback']['knots'])
pivot=np.asarray(reg['effect_pivot_xyz_m']);center=np.asarray(reg['physical_box_proxy_center_m']);rad=np.asarray(reg['physical_box_proxy_size_m'])/2.;birth=reg['authored_birth_phase_offsets'];styles=reg['packet_style_seed']
old_tone=np.asarray(S['srgb2linear'](np.array([.40,.415,.43])))
def parcel(age,style):
 wave=2*np.pi*(.76*age+style)
 cen=np.array([.83*age**2+.095*np.sin(wave)*sm(0,.5,age),2.40*age,-.19*age+.14*np.sin(wave+.73)*sm(0,.43,age)])
 size=np.array([.115+(.32+.09*style)*age,.21+(.23-.06*style)*age,.105+(.25+.06*style)*age])
 lean=np.array([.05+.42*age,-.07+.14*np.sin(wave)])
 wt=sm(0,.085,age)*(1-sm(.49,1,age))*(.86+.24*style)/(1+.7*age)
 src=np.array([np.interp(age,np.linspace(0,1,5),knots[:,i]) for i in range(3)])
 return cen,size,lean,wt,src
def transform(o,V,cen,size,lean):
 p=(o-cen).copy();v=V.copy();p[[0,2]]-=lean*p[1];v[:,[0,2]]-=v[:,1:2]*lean
 return p/size,v/size
def integrate(o,V,end,t):
 mass=np.zeros(len(V));J=np.zeros((len(V),3))
 for b,st in zip(birth,styles):
  s=(t+b)%1.;cen,size,lean,wt,source=parcel(s,st);p,v=transform(o,V,cen,size,lean)
  a=(v*v).sum(1);t0=-(v*p).sum(1)/a;closest=p+v*t0[:,None];k=1.-(closest*closest).sum(1)
  half=np.sqrt(np.maximum(k,0)/a);lo=np.maximum(-half,-t0);hi=np.minimum(half,end-t0)
  def F(d):q=d*d;return d*(k*k-2/3*k*a*q+.2*a*a*q*q)
  q=np.where((k>0)&(hi>lo),np.maximum(0,F(hi)-F(lo)),0)*wt
  mass+=q;J+=q[:,None]*source
 total=np.minimum(.30,1.-np.exp(-.90*mass))*(1.-sm(18,34,np.linalg.norm(o-center)))
 return np.where(total>=1e-5,total,0),J/np.maximum(mass[:,None],1e-12)
def independent_integral(o,V,end,t):
 # Direct midpoint integration within each unclipped physical parcel support bounding interval.
 sums=np.zeros(len(V))
 for b,st in zip(birth,styles):
  cen,size,lean,wt,source=parcel((t+b)%1.,st);p,v=transform(o,V,cen,size,lean)
  a=(v*v).sum(1);t0=-(v*p).sum(1)/a;k=1.-((p+v*t0[:,None])**2).sum(1);half=np.sqrt(np.maximum(k,0)/a);lo=np.maximum(-half,-t0);hi=np.minimum(half,end-t0);width=np.maximum(0,hi-lo)
  ts=(t0+lo)[:,None]+width[:,None]*(np.arange(768)+.5)/768
  q=p[None,None,:]+v[:,None,:]*ts[:,:,None]
  den=np.maximum(0,1.-(q*q).sum(2))**2
  sums+=wt*width*den.mean(1)
 a=np.minimum(.30,1-np.exp(-.90*sums))*(1.-sm(18,34,np.linalg.norm(o-center)))
 return np.where(a>=1e-5,a,0.)
def setup(n):
 if n=='opposite':
  d=stockR/'r2/inspection-inputs';meta=json.loads((d/'opposite-source-receipt.json').read_text());f=d/'opposite-linear.exr'
 else:
  meta=json.loads((inp/'raw'/(n+'.json')).read_text());f=inp/'raw'/(n+'.exr')
 assert sha(f.read_bytes())==meta['raw_linear_sha256'],n
 I=linear(f);H,W=I.shape[:2];cam=meta['camera'];eye=np.asarray(cam['eye'],float);D=norm(np.asarray(cam['target'])-eye);right=norm(np.cross(D,[0,1,0]));up=norm(np.cross(right,D));lens=cam['lens_mm']
 o=eye-pivot
 corners=np.array([center+rad*[a,b,c] for a in [-1,1] for b in [-1,1] for c in [-1,1]])
 rel=corners-o;z=rel@D;assert min(z)>0
 px=(.5+(rel@right)/z*lens/36.)*W;py=(.5+(rel@up)/z*lens/36.*W/H)*H
 x0=max(0,math.floor(px.min())-2);x1=min(W,math.ceil(px.max())+2);y0=max(0,math.floor(py.min())-2);y1=min(H,math.ceil(py.max())+2)
 if x0>=x1 or y0>=y1:return I,o,None,None,None,None,cam,sha(f.read_bytes()),None
 Y,X=np.mgrid[y0:y1,x0:x1];dr=norm(D+((X+.5)/W-.5)[...,None]*36/lens*right+((Y+.5)/H-.5)[...,None]*36*H/W/lens*up).reshape(-1,3);Y=Y.ravel();X=X.ravel()
 dists=np.fromiter(((lambda a:a if a is not None else 45.)(tree.ray_cast(Vector(eye),Vector(v),45)[3]) for v in dr),float,count=len(dr))
 return I,o,dr,dists,Y,X,cam,sha(f.read_bytes()),[x0,y0,x1,y1]
def compose(I,Y,X,alpha,J,fraction=.44):
 A=I.copy();A[Y,X]=I[Y,X]*(1-alpha[:,None])+fraction*J*alpha[:,None];return A
for n in ['court','opposite']:
 I,o,V,G,Y,X,cam,base,rect=setup(n);assert V is not None,n
 phases=[];worst=0.;best=None
 for phase in range(24):
  t=phase/24
  A,J=integrate(o,V,G,t);wrong,_=integrate(o,V,np.full(len(V),45.),t)
  picked=np.linspace(0,len(V)-1,min(len(V),521),dtype=int)
  e=np.max(abs(A[picked]-independent_integral(o,V[picked],G[picked],t)));worst=max(worst,e)
  assert e<.000003 and np.max(A-wrong)<.000001,(n,phase,e,np.max(A-wrong))
  active=A>.01;entry={'phase':t,'sky_pixels_alpha_gt_1pct':int((active&(G>=44.99)).sum()),'real_occluded_pixels_where_no_depth_gt_1pct':int(((A==0)&(wrong>.01)).sum()),'peak_alpha':float(A.max()),'alpha_sum':float(A.sum())};phases.append(entry)
  if best is None or entry['alpha_sum']>best['alpha_sum']:best=entry
 t=best['phase'];A,J=integrate(o,V,G,t);wrong,Jw=integrate(o,V,np.full(len(V),45.),t)
 D=compose(I,Y,X,A,J);orig=compose(I,Y,X,A,np.repeat(old_tone[None,:],len(A),axis=0),1.)
 for tag,im in [('clear',I),('r1-tone',orig),('measured',D),('bad-opaque',compose(I,Y,X,wrong,Jw)),('scatter-030',compose(I,Y,X,A,J,.30)),('scatter-068',compose(I,Y,X,A,J,.68))]:wr(n+'-'+tag+'.png',im)
 m={'asset':'M-SMOKE-002 Rookwell R3_RECOVERY','proof_scope':'Actual immutable Overcourt Cycles CPU reference plus exact original mesh BVH and CPU replay of authored shader. No native GPU performance/appearance claim.','camera':cam,'reference_sha256':base,'actual_original_geometry_sha256':S['pins'],'raster':[I.shape[1],I.shape[0]],'raster_bbox_bottom_origin':rect,'phase_results':phases,'selected_phase':t,'max_midpoint_vs_analytic_alpha_difference':float(worst),'native_measured_linear_knots':knots.tolist(),'full_linear_max_change':float(abs(I-D).max()),'preview_sha256':{p.name:sha(p.read_bytes()) for p in (r/'previews').glob(n+'-*.png')}}
 (r/'evidence'/(n+'-actual-optics.json')).write_text(json.dumps(m,indent=2,allow_nan=False)+'\n')
 print(n, 'best',best,'reference alpha maximum error',worst,flush=True)
 # Full true shader phase sweep, 90 actual images at 12 fps. After this pass only encoded candidate evidence is retained.
 out=r/'previews'/(n+'-motion-temp')
 out.mkdir(exist_ok=True);S['wr'].__globals__['out']=out
 for i in range(90):
  A,J=integrate(o,V,G,i/90);wr(f'{i:03}.png',compose(I,Y,X,A,J))
 S['wr'].__globals__['out']=r/'previews'
