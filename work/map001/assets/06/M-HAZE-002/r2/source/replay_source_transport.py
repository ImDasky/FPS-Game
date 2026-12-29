"""Re-run original physically registered cameras in linear working space with actual native material readback.
Blender -b -t 2 -P thisfile -- ORIGINAL_INPUTS ORIGINAL_STREET_FOUNDATION."""
import sys,runpy,json,math,hashlib
from pathlib import Path
from mathutils import Vector
import numpy as np,bpy
r=Path(__file__).resolve().parents[1];base=r.parent/'r1';a=sys.argv[sys.argv.index('--')+1:];inp,stock=map(lambda p:Path(p).resolve(),a[:2]);old=sys.argv[:];sys.argv=['blender','--',str(inp),str(stock),'init-only'];S=runpy.run_path(str(base/'source/optical_replay.py'));sys.argv=old
raw=S['linear'];sc=S['sc'];sky=S['opaquetree'];N=S['norm'];smooth=S['smooth'];center=S['center'];rad=S['rad'];new=r/'previews';out=r/'evidence';sha=S['sha'];knots=json.loads((out/'primary-native.json').read_text())['engine_readback_scene_linear'];mat=np.array([[knots[f'knot_{j}{i}'] for i in range(3)] for j in range(3)])
def incoming(xz):
 v=np.clip(xz/.85+1,0,2);i=np.minimum(v[:,0].astype(int),1);j=np.minimum(v[:,1].astype(int),1);x=(v[:,0]-i)[:,None];z=(v[:,1]-j)[:,None]
 return ((1-x)*mat[j,i]+x*mat[j,i+1])*(1-z)+((1-x)*mat[j+1,i]+x*mat[j+1,i+1])*z
def transport(o,d,hit,steps=0):
 p=(o-center)/rad;v=d/rad;w=np.where(np.abs(v)>1e-7,v,1e-50)
 lo=np.minimum((-1-p)/w,(1-p)/w);hi=np.maximum((-1-p)/w,(1-p)/w)
 v0=np.abs(v)<1e-7;lo=np.where(v0,np.where(np.abs(p)>1,1.,-1e5),lo);hi=np.where(v0,np.where(np.abs(p)>1,-1.,1e5),hi)
 ent=np.maximum(0,lo.max(axis=-1));ex=np.minimum(hit,hi.min(axis=-1));l=np.maximum(0,ex-ent);m=l>0
 trans=np.ones_like(l);S0=np.zeros((*l.shape,3));acc=np.zeros((int(m.sum()),3));told=np.ones(int(m.sum()))
 def sample(t,w):
  nonlocal acc,told
  q=p+v[m]*(ent[m]+l[m]*t)[:,None];h=np.maximum(0,1-q[:,[0,2]]**4);lift=q[:,1]+.16*q[:,0]-.12*q[:,2]+.085*(q[:,0]+.3*q[:,2])**2
  rho=h[:,0]**2*h[:,1]**2*smooth(-1,-.73,q[:,1])*(1-smooth(-.61,.82,lift));dtau=.052*rho*l[m]*w;T=np.exp(-dtau)
  acc+=told[:,None]*(1-T)[:,None]*incoming(q[:,[0,2]]);told*=T
 if steps:
  for i in range(steps):sample((i+.5)/steps,1./steps)
 else:
  for i in range(4):
   sample((i+.5-.288675134595)/4,.125);sample((i+.5+.288675134595)/4,.125)
 trans[m]=told;A=np.minimum(.22,1-trans)*(1-smooth(20,32,np.linalg.norm(o-center)));A=np.where(A>=1e-5,A,0)
 S0[m]=acc/np.maximum(1e-7,1-told)[:,None]
 return A,S0
def write(fn,A):
 h,w,_=A.shape;im=bpy.data.images.new(fn,width=w,height=h,alpha=True,float_buffer=True);im.pixels.foreach_set(np.concatenate([A.astype('f'),np.ones((h,w,1),'f')],axis=2).ravel());im.save_render(str(new/fn),scene=sc);bpy.data.images.remove(im)
cases=[(c,inp/'raw'/(c['key']+'.json'),inp/'raw'/(c['key']+'.exr')) for c in S['registration']['cameras']]
hold=r/'inspection-inputs/opposite-source-receipt.json'
if hold.exists():
 jc=json.loads(hold.read_text());assert jc['camera']['key']=='opposite' and 'opposite' not in json.loads((r/'source/measured-overcourt-airlight.json').read_text())['input_raw_frames_sha256']
 cases.append((jc['camera'],hold,hold.parent/'opposite-linear.exr'))
requested=a[2:];cases=[k for k in cases if not requested or k[0]['key'] in requested]
for cam,rcpath,e in cases:
 name=cam['key'];j=json.loads(rcpath.read_text());assert sha(e.read_bytes())==j['raw_linear_sha256'];I=raw(e);H,W=I.shape[:2];o=np.asarray(cam['eye']);forward=N(np.asarray(cam['target'])-o);right=N(np.cross(forward,[0,1,0]));up=N(np.cross(right,forward));lens=cam['lens_mm']
 yy,xx=np.mgrid[0:H,0:W];D=N(forward+((xx+.5)/W-.5)[:,:,None]*36/lens*right+((yy+.5)/H-.5)[:,:,None]*36*H/W/lens*up);eye=Vector(o)
 def first(ray):
  t=sky.ray_cast(eye,Vector(ray),45)[3];return t if t is not None else 45.
 depth=np.fromiter((first(q) for q in D.reshape(-1,3)),dtype=float,count=H*W).reshape(H,W);A,bounced=transport(o,D,depth);oldA=S['optical'](o,D,depth);oldA=np.where(oldA>=.00001,oldA,0.)
 assert np.max(np.abs(A-oldA))<1e-11
 sample=slice(None,None,19);ds=D[sample,sample];ts=depth[sample,sample];af,F=transport(o,ds,ts,512);asc,ss=transport(o,ds,ts);err=np.max(abs(F*af[:,:,None]-ss*asc[:,:,None]));assert err<.00055
 full=I*(1-A[:,:,None])+A[:,:,None]*bounced;constantR1=I*(1-A[:,:,None])+A[:,:,None]*S['tint'];flatR2=I*(1-A[:,:,None])+A[:,:,None]*mat[1,1]
 fn=name+'-marshbank-measured.png';write(fn,full);affected=A>.004;clear=(A==0);assert np.max(abs(full[clear]-I[clear]))==0.
 t={'asset':'M-HAZE-002 R2','source_scope':'CPU linear optical transport on original corrected Overcourt Cycles photo and actual opaque native mesh depth, not native GPU rendering. Scene-linear encoded samples read from real imported Godot material.','original_raw_sha256':j['raw_linear_sha256'],'view_used_to_measure_radiance_knots':name!='opposite','image_size':[W,H],'exact_same_as_r1_density_max_abs_error':float(np.max(abs(A-oldA))),'peak_alpha':float(A.max()),'pixels_above_0.4_percent_opacity':int(affected.sum()),'all_zero_abs_delta_at_zero_opacity':True,'clear_sky_pixels_modified':int(np.count_nonzero(A[depth>=44.9999])),'max_512step_scatter_component_error':float(err),'mean_abs_scene_linear_shift_from_R1':float(abs(full-constantR1).mean()),'max_abs_difference_from_flat_center_knot':float(abs(full-flatR2).max()),'output_sha256':sha((new/fn).read_bytes())};(out/(name+'-measured-optics.json')).write_text(json.dumps(t,indent=2)+'\n');print(name,t,flush=True)
