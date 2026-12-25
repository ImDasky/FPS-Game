"""Interrogate actual frozen R5 and R6 native triangle surfaces against the new physical mould-stop design.
A fine field of normal-incidence rays at the 4th groove, centre/ends plus unchanged central straight zone. No renderer result implied."""
from pathlib import Path
import json,sys,math,hashlib
import numpy as np
d5=Path(sys.argv[1]);d6=Path(sys.argv[2])
def read(d,tag):
 q=json.loads((d/(tag+'-Apron.readback.json')).read_text());ii=np.array(q['idx']).reshape(-1,3);return np.array(q['p'])[ii],np.array(q['n'])[ii]
def hit(tr,ns,xz):
 p=tr[:,:,:2];u=p[:,1]-p[:,0];v=p[:,2]-p[:,0];d=u[:,0]*v[:,1]-u[:,1]*v[:,0];relative=xz-p[:,0];ok=np.abs(d)>1e-12
 uu=np.zeros(len(d));vv=np.zeros(len(d));uu[ok]=(relative[ok,0]*v[ok,1]-relative[ok,1]*v[ok,0])/d[ok];vv[ok]=(u[ok,0]*relative[ok,1]-u[ok,1]*relative[ok,0])/d[ok];ok &= (uu>=-1e-5)&(vv>=-1e-5)&(uu+vv<=1+1e-5)
 ids=np.where(ok)[0];assert len(ids)
 depth=(1-uu[ids]-vv[ids])*tr[ids,0,2]+uu[ids]*tr[ids,1,2]+vv[ids]*tr[ids,2,2];j=ids[np.argmax(depth)];nn=ns[j,0]*(1-uu[j]-vv[j])+ns[j,1]*uu[j]+ns[j,2]*vv[j];nn/=np.linalg.norm(nn)
 return (-tr[j,0,2]*(1-uu[j]-vv[j])-tr[j,1,2]*uu[j]-tr[j,2,2]*vv[j])-.048,nn
def sum0(e):return {'rms':float(np.sqrt(np.mean(np.square(e)))),'p95':float(np.quantile(np.abs(e),.95)),'peak':float(np.max(abs(np.array(e))))}
q={'scope':'Analytic half-ellipse stop is a new construction target compared against actual two shipped-candidate native triangles; positive measurements cannot alone approve aesthetics. Author/profile central crosssection deliberately fixed.','rows':{}}
pitch=(1.3775-.153-.16)/8.;half=.435*pitch;c=.153+.08+3.5*pitch;rad=.0575;dep=.0155
for lv in ('Near','Far'):
 dd={};mid={}
 for src,d in [('R5',d5),('R6',d6)]:
  alltri,alln=read(d,lv);m=(alltri[:,:,0].max(1)>c-half-.01)&(alltri[:,:,0].min(1)<c+half+.01)&(alltri[:,:,1].max(1)>.39)&(alltri[:,:,1].min(1)<.86);tri=alltri[m];norms=alln[m];e=[];a=[];mm=[]
  for hh in np.linspace(.7901,.851,24):
   for xx in c+half*np.linspace(-1.075,1.075,43):
    dx=xx-c;dz=hh-.790;r=((dx/half)**2+(dz/rad)**2)**.5;depth=dep*.5*(1+math.cos(math.pi*r)) if r<1 else 0
    if 1e-7<r<1:
     ddv=-dep*.5*math.pi*math.sin(math.pi*r);nn=np.array([ddv*dx/(r*half*half),ddv*dz/(r*rad*rad),1.]);nn/=np.linalg.norm(nn)
    else:nn=np.array([0,0,1])
    hd,hn=hit(tri,norms,np.array([xx,hh]));e.append((hd-depth)*1000);a.append(math.degrees(math.acos(np.clip(nn@hn,-1,1))))
  for xx in c+half*np.linspace(-1.05,1.05,89):mm.append(hit(tri,norms,np.array([xx,.441]))[0])
  dd[src]={'actual_terminal_samples':len(e),'deviation_from_new_elliptic_cast_stop_mm':sum0(e),'native_interpolated_normal_deviation_from_new_profile_degrees':sum0(a)}
  mid[src]=np.array(mm)
 dd['middle_zone_two_actual_depths_difference_mm']=sum0((mid['R5']-mid['R6'])*1000)
 q['rows'][lv]=dd
q['unchanged_physical_runtime_OBJ']=[f.name for f in sorted((d5.parents[1]/'source/native').glob('*.obj')) if f.read_bytes()==(d6.parents[1]/'source/native'/f.name).read_bytes()]
s5=(d5.parents[1]/'source/native/PF_URB_Shallow_Inset_Courtyard_Loggia_002.tscn').read_text();s6=(d6.parents[1]/'source/native/PF_URB_Shallow_Inset_Courtyard_Loggia_002.tscn').read_text()
q['scene_and_collision_shapes_identical_except_two_explicit_apron_lod_thresholds']=s6.replace('visibility_range_end = 7.0','visibility_range_end = 13.0').replace('visibility_range_begin = 7.0','visibility_range_begin = 13.0')==s5
q['sha256_scene5']=hashlib.sha256(s5.encode()).hexdigest();q['sha256_scene6']=hashlib.sha256(s6.encode()).hexdigest()
(d6/'actual-both-terminal-profile-comparison.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q['rows'],indent=2))
