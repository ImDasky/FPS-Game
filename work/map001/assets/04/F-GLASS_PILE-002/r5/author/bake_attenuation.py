"""Bake one 24×24 three-channel *linear data* attenuation lookup per held native mesh. Three angle anchors, one bilinearly filtered GPU lookup; encoded log path-length correction remains tied to that mesh's already calibrated caliper. Fit geometric directional path measurements only, no photograph/camera target color. Ground-truth rays that do not leave within 14 interfaces are excluded and counted, not guessed."""
import hashlib,json,os
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import sparse
from scipy.optimize import minimize
root=Path(__file__).resolve().parents[1];src=Path(os.environ.get('COMBER_SAMPLES',root/'proof'/'work'));out=root/'production/maps'
s=24;A=np.array([.14,.51,.89]);logmin=-1.25;logmax=2.0 # log2 scale ∈ [~.42,4]; bounds on approximation, not physical limit
materials={'AmberHeel':[43,170,430],'OliveShoulder':[124,65,265]}
def basis(rows):
 n=len(rows);rows_idx=np.arange(n);x=np.clip(rows[:,2]*s-.5,0,s-1);y=np.clip(rows[:,3]*s-.5,0,s-1);x0=x.astype(int);y0=y.astype(int);z=np.interp(rows[:,4],A,np.arange(3));z0=z.astype(int);col=[];w=[]
 for dx in [0,1]:
  for dy in [0,1]:
   for dz in [0,1]:
    i=np.minimum(s-1,x0+dx);j=np.minimum(s-1,y0+dy);k=np.minimum(2,z0+dz)
    col.append((j*s+i)*3+k);w.append((x-x0 if dx else 1-(x-x0))*(y-y0 if dy else 1-(y-y0))*(z-z0 if dz else 1-(z-z0)))
 return sparse.coo_matrix((np.concatenate(w),(np.tile(rows_idx,8),np.concatenate(col))),shape=(n,s*s*3)).tocsr()
def smoothing():
 u=np.arange(s*s*3).reshape(s,s,3);edge=[]
 for axis in [0,1,2]:
  prev=np.take(u,range(u.shape[axis]-1),axis=axis).ravel();nxt=np.take(u,range(1,u.shape[axis]),axis=axis).ravel()
  st=.11 if axis==2 else .24
  for x,y in zip(prev,nxt):edge.append((x,y,st))
 i,j,wt=np.asarray(edge).T;N=len(i);r=np.arange(N);return sparse.coo_matrix((np.r_[wt,-wt],(np.r_[r,r],np.r_[i,j].astype(int))),shape=(N,s*s*3)).tocsr()
SM=smoothing();R=SM.T@SM+0.025*sparse.eye(s*s*3)
def metrics(r,b,linear,absorption):
 if not len(r):return {'rays':0,'coverage':'Outside the fixed camera frame. No measure or score.','channel_error_decrease_percent':None}
 aug=r[:,5]*np.exp2(b@linear);ref=np.exp(-r[:,6,None]*absorption);old=np.exp(-r[:,5,None]*absorption);new=np.exp(-aug[:,None]*absorption)
 a=np.abs(old-ref);z=np.abs(new-ref);res={'rays':len(r),'transmission_R4_RGB_MAE':a.mean(0).round(6).tolist(),'transmission_R5_RGB_MAE':z.mean(0).round(6).tolist(),'mean_R4_abs':round(float(a.mean()),7),'mean_R5_abs':round(float(z.mean()),7),'R4_RGB_RMSE':round(float(np.sqrt(np.mean(a*a))),7),'R5_RGB_RMSE':round(float(np.sqrt(np.mean(z*z))),7),'channel_error_decrease_percent':round(float(100*(1-z.mean()/max(a.mean(),1e-20))),3),'fraction_new_nearer':round(float(np.mean(z.mean(1)<a.mean(1))),5),'multiple_internal_reflections':int((r[:,7]>0).sum())}
 for name,t in [('unreflected',r[:,7]==0),('with_internal_reflections',r[:,7]>0)]:
  if np.any(t):res[name]={'rays':int(t.sum()),'R4_RGB_abs':round(float(a[t].mean()),7),'R5_RGB_abs':round(float(z[t].mean()),7)}
 return res
for key,abc in materials.items():
 arr=np.load(src/(key+'-paths.npz'))['rows'].astype('float64');train=arr[arr[:,0]==0];absorption=np.array(abc)/1000;B=basis(train);BT=B.T.tocsr();ref=np.exp(-train[:,6,None]*absorption);base=train[:,5,None]*absorption
 def loss(j):
  t=base*np.exp2(B@j)[:,None];v=np.exp(-t);res=v-ref
  # Weighted toward absolute transmission, not artificially preserving long outlier lengths that transmit near-zero regardless.
  regular=R@j;return float(.5*(res*res).sum()+.5*np.dot(j,regular)),np.asarray(BT@(-np.log(2)*(res*v*t).sum(1))).ravel()+regular
 opt=minimize(loss,np.zeros(s*s*3),jac=True,method='L-BFGS-B',bounds=[(logmin,logmax)]*(s*s*3),options={'maxiter':185,'ftol':1e-11,'gtol':1e-5,'maxcor':12})
 direct=np.uint8(np.clip(np.rint((opt.x-logmin)/(logmax-logmin)*255),0,255)).reshape((s,s,3));path=out/(key+'_OpticalPath.png');Image.fromarray(direct[::-1],mode='RGB').save(path,optimize=True)
 # Metrics require actual decoded, 8-bit shipped PNG, never the ideal float fit.
 real=np.asarray(Image.open(path))[::-1].reshape(-1).astype('float64')/255*(logmax-logmin)+logmin;status={'object':key,'method':'Geometric OBJ volume rays, one isolated mesh, IOR 1.51. Beer transmission only; no illumination, GPU, or finished asset claim. Groups and fixed cameras withheld from fit; residuals of escaped rays only, not perfect glass.','channels_absorption_per_m':abc,'shader_data_sampling':'24x24 linear, RGB angular anchors = 0.14/0.51/0.89 NDV; scale = exp2(-1.25+3.25*interpolated_texel). No change to physical screen displacement.', 'tracing_meta':json.loads((src/(key+'-cameras.json')).read_text()),'source_sha':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'png_sha':hashlib.sha256(path.read_bytes()).hexdigest(),'source_samples_sha':hashlib.sha256((src/(key+'-paths.npz')).read_bytes()).hexdigest(),'fit_diagnostics':{'optimizer_success':bool(opt.success),'iters':int(opt.nit),'message':str(opt.message)},'groups':{}}
 for n,sel in [('in_sample',arr[:,0]==0),('withheld_orbits',arr[:,0]==1),('withheld_actual_cameras',arr[:,0]==2),('all_withheld',arr[:,0]!=0)]+[(f'camera_{c}',arr[:,1]==c)for c in range(20,29)]:
  r=arr[sel];status['groups'][n]=metrics(r,basis(r),real,absorption)
 # Error-sided deliberate bad mapping: mirror original atlas before reading. If claimed correction only darkened everything, this would work just as well.
 r=arr[arr[:,0]!=0];wrong=r.copy();wrong[:,2]=1.-wrong[:,2];wrong[:,3]=1.-wrong[:,3]
 status['wrong_UV_negative']=metrics(r,basis(wrong),real,absorption)
 # Uniform per-asset scalar (single best factor in training) is a second, stronger negative comparator
 def uniloss(t):
  e=base*np.exp2(t);return np.square(np.exp(-e)-ref).sum()
 from scipy.optimize import minimize_scalar
 uni=minimize_scalar(uniloss,bounds=(logmin,logmax),method='bounded');status['single_uniform_fit_all_withheld']=metrics(r,basis(r),np.full(s*s*3,uni.x),absorption);status['uniform_scale']=float(2**uni.x)
 whole=status['groups']['all_withheld']; nonempty=[status['groups'][f'camera_{i}']for i in range(20,29)if status['groups'][f'camera_{i}']['rays']]; status['gates']={'all_withheld_MAE_decreases':whole['channel_error_decrease_percent']>0,'every_supported_unseen_camera_improves':all(v['channel_error_decrease_percent']>0 for v in nonempty),'beats_uniform_mean_tint':whole['mean_R5_abs']<status['single_uniform_fit_all_withheld']['mean_R5_abs'],'deliberately_flipped_UV_is_worse':whole['mean_R5_abs']<status['wrong_UV_negative']['mean_R5_abs'],'R5_RMSE_lower':whole['R5_RGB_RMSE']<whole['R4_RGB_RMSE']}
 assert all(status['gates'].values()),status['gates']
 (root/'proof'/(key+'-attenuation-validated.json')).write_text(json.dumps(status,indent=2,allow_nan=False)+'\n')
 print(key,[(n,v['rays'],v['channel_error_decrease_percent'])for n,v in status['groups'].items()], 'wrong',status['wrong_UV_negative']['channel_error_decrease_percent'],'uniform',status['single_uniform_fit_all_withheld']['channel_error_decrease_percent'],flush=True)
