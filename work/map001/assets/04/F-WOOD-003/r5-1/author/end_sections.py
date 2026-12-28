"""Derive candidate and frozen-control test locations in native metres. No material is examined."""
from pathlib import Path
import sys,json,hashlib,numpy as np
P=Path(__file__).resolve().parents[1];old=Path(sys.argv[1]);proof=P/'proof';
def load(p):
 v=[];f=[]
 for l in p.read_text().splitlines():
  if l.startswith('v '):v.append(tuple(map(float,l[2:].split())))
  if l.startswith('f '):f.append(tuple(int(k.split('/')[0])-1 for k in l[2:].split()))
 return np.array(v)[np.array(f)]
def tip(tri,z):
 x=tri[:,:,0];zz=tri[:,:,2];xx=np.roll(x,-1,axis=1);zz2=np.roll(zz,-1,axis=1)
 valid=(np.minimum(zz,zz2)<z)&(z<np.maximum(zz,zz2))
 t=np.divide(z-zz,zz2-zz,out=np.zeros(zz.shape),where=valid)
 return np.max((x+(xx-x)*t)[valid])
def sec(tri,x,z):
 a=tri[:,0];b=tri[:,1];c=tri[:,2];e=b-a;f=c-a;d=e[:,0]*f[:,2]-e[:,2]*f[:,0];v=np.abs(d)>1e-16
 s=np.divide((x-a[:,0])*f[:,2]-(z-a[:,2])*f[:,0],d,out=np.zeros(len(d)),where=v)
 t=np.divide(e[:,0]*(z-a[:,2])-e[:,2]*(x-a[:,0]),d,out=np.zeros(len(d)),where=v)
 mask=v&(s>=-1e-8)&(t>=-1e-8)&(s+t<=1+1e-8);ys=np.sort((a[:,1]+e[:,1]*s+f[:,1]*t)[mask]);return [float(h) for i,h in enumerate(ys) if i==0 or h-ys[i-1]>.000005]
R={}
for tier in ('Near','Far'):
 a=load(old/f'SM_Avenwood_{tier}.obj');b=load(P/'production/meshes'/f'SM_Avenwood_{tier}.obj')
 # Only projected geometry near the broken end affects these ray probes.
 a=a[a[:,:,0].max(1)>.079];b=b[b[:,:,0].max(1)>.079]
 cases={'upper_ribbon':[],'upper_loss':[],'lower_ribbon':[],'lower_loss':[]};span={}
 for l,(lo,hi) in [('upper',(-.010,.008)),('lower',(.015,.035))]:
  all_d=[]
  for z in np.arange(lo+.0000397,hi,.00015):
   xo=tip(a,z);xn=tip(b,z);d=xn-xo;all_d.append(d)
   if abs(d)<.0003:continue
   x=xo+.35*d if d>0 else xn-.35*d
   ya=sec(a,x,z);yb=sec(b,x,z);cy=yb if d>0 else ya;empty=ya if d>0 else yb
   if len(cy)!=2 or empty or cy[1]-cy[0]<.00016:continue
   cases[l+('_ribbon' if d>0 else '_loss')].append({'xz':[x,z],'old_y':ya,'new_y':yb,'signed_projected_tip_delta_mm':float(d)*1000})
  span[l]={'minimum_mm':float(min(all_d))*1000,'maximum_mm':float(max(all_d))*1000}
 R[tier]={'span':span,'sets':{},'source_sha256':hashlib.sha256((P/'production/meshes'/f'SM_Avenwood_{tier}.obj').read_bytes()).hexdigest()}
 for k,items in cases.items():
  assert len(items)>=3,(tier,k,len(items),span)
  idx=np.linspace(0,len(items)-1,min(7,len(items))).round().astype(int);R[tier]['sets'][k]=[items[i]for i in idx]
 print(tier,span,{k:len(x) for k,x in R[tier]['sets'].items()})
(proof/'physical-runout-stations.json').write_text(json.dumps(R,indent=2)+'\n')
