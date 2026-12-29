"""Actual independent final postselection source audit. Final fresh probe set never influenced selection. Exact source contour sample positions and perimeter, native saved triangle shape. No new surface changes."""
from pathlib import Path
import json,hashlib,sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.spatial import cKDTree
from scipy.stats import qmc
r=Path(__file__).resolve().parents[1];R1=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else r.parent/'buff-brick-r1';R2=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else r.parent/'buff-brick-r2';E=r/'evidence';P=r/'production';D1=R1/'production';A=R2/'production/SM_Tallowick_BuffBrick_1_1_Near_LipR2.obj';B=P/'SM_Tallowick_BuffBrick_1_1_Near_LipR21.obj';sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
d=json.loads((E/'actual-localized-optimized-lip-topology.json').read_text());assert sha(A)==d['exact_r2_prior_near_sha256'] and sha(B)==d['new_actual_near_sha256']
for name,h in d['all_shared_runtime_material_maps_unchanged'].items():assert sha(D1/name)==h
raw=np.asarray(Image.open(D1/'brown_brick_02_disp_2k.png'));H=2048;W=1000.;orig=json.loads((R1/'evidence/true-physical-material.json').read_text());height=(gaussian_filter(raw[...,0].astype(np.float32)/255.,1.1,mode='wrap')-orig['zero_source_quantile'])*orig['geometry_calibration_mm_per_unit']
sx=(np.roll(height,-1,1)-np.roll(height,1,1))*(H/(2*W));sz=(np.roll(height,-1,0)-np.roll(height,1,0))*(H/(2*W))
def sample(field,x,z):
 x,z=np.broadcast_arrays(x,z);rc=[(z.ravel()%W)*H/W-.5,(x.ravel()%W)*H/W-.5];return map_coordinates(field,rc,order=1,mode='grid-wrap').reshape(x.shape)
def load_obj(p):
 v=[];u=[];n=[];f=[]
 for line in p.read_text().splitlines():
  a=line.split()
  if not a:continue
  if a[0]=='v':v.append(list(map(float,a[1:4])))
  elif a[0]=='vt':u.append(list(map(float,a[1:3])))
  elif a[0]=='vn':n.append(list(map(float,a[1:4])))
  elif a[0]=='f':f.append([int(x.split('/')[0])-1 for x in a[1:]])
 return np.array(v),np.array(u),np.array(n),np.array(f)
def actual_interp(V,F,controls):
 T=V[F]*1000.;q=T[:,:,[0,2]];ts=q.mean(axis=1);tree=cKDTree(ts);ks=tree.query(controls,k=min(40,len(T)))[1];out=np.empty(len(controls));miss=0
 for i,(pt,ids)in enumerate(zip(controls,ks)):
  A=q[ids][:,0]-q[ids][:,2];B=q[ids][:,1]-q[ids][:,2];Q=pt-q[ids][:,2];det=A[:,0]*B[:,1]-A[:,1]*B[:,0];u=(Q[:,0]*B[:,1]-Q[:,1]*B[:,0])/det;v=(A[:,0]*Q[:,1]-A[:,1]*Q[:,0])/det;w=1.-u-v;inside=(u>=-1e-7)&(v>=-1e-7)&(w>=-1e-7)
  if inside.any():k=np.flatnonzero(inside)[0];tid=ids[k];out[i]=u[k]*T[tid,0,1]+v[k]*T[tid,1,1]+w[k]*T[tid,2,1]
  else:
   miss+=1;ids=np.flatnonzero(np.all(q.min(1)<=pt+1e-7,axis=1)&np.all(q.max(1)>=pt-1e-7,axis=1));assert len(ids)
   for tid in ids:
    A=q[tid,0]-q[tid,2];B=q[tid,1]-q[tid,2];Q=pt-q[tid,2];dd=A[0]*B[1]-A[1]*B[0];u=(Q[0]*B[1]-Q[1]*B[0])/dd;v=(A[0]*Q[1]-A[1]*Q[0])/dd
    if min(u,v,1.-u-v)>=-1e-7:out[i]=u*T[tid,0,1]+v*T[tid,1,1]+(1.-u-v)*T[tid,2,1];break
   else:raise RuntimeError(pt)
 return out,miss
def stats(e):return {'rms_mm':float(np.sqrt(np.mean(e**2))),'p50_mm':float(np.percentile(abs(e),50)),'p95_mm':float(np.percentile(abs(e),95)),'max_mm':float(abs(e).max())}

V,U,N,F=load_obj(A);Q,T,M,G=load_obj(B);border=480;feature=5412;total=border+feature
assert np.array_equal(V[:total],Q[:total]) and np.array_equal(U[:total],T[:total]);assert np.array_equal(N[:border],M[:border])
# Final prespecified novel independent strata. 8192 spatial scrambled Sobol from fixed distinct seed.
ct=qmc.Sobol(d=2,scramble=True,seed=9993127).random_base2(13)*500.+500.;truth=sample(height,*ct.T);a,_=actual_interp(V,F,ct);b,_=actual_interp(Q,G,ct)
# Source-confirmed retained contour stations, independent different within-arc shifts: .91mm perpendicular and .47mm tangential, neither training grid nor earlier evaluation paths used these. Preserve actual source coordinates and compare both triangles.
cf=V[border:total:3][:,[0,2]]*1000.;g=np.c_[sample(sx,*cf.T),sample(sz,*cf.T)];g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-8);tg=np.c_[-g[:,1],g[:,0]];cf=np.vstack([cf+.91*g+.47*tg,cf-.91*g-.47*tg]);cf=cf[(cf[:,0]>500.05)&(cf[:,0]<999.95)&(cf[:,1]>500.05)&(cf[:,1]<999.95)];u=sample(height,*cf.T);aa,_=actual_interp(V,F,cf);bb,_=actual_interp(Q,G,cf)
# Actual R2/R21 pair delta records, not proof of photogrammetry metrology; real source machine quantization.
quant=orig['geometry_calibration_mm_per_unit']/255.
out={'scope':'Final postselection genuinely fresh Sobol/contour-shift controls, no reuse from training/previous selection. Only exact unchanged R1 source and exported R2/R21 triangle geometry. Prior trial metrics retained separately; earlier control comparisons influenced final budget, this fresh set did not.','source_height_code_mm':quant,'exact_feature_position_uv_count':feature,'exact_prior_border_position_uv_normal_count':border,'novel_global_samples':len(ct),'novel_lip_samples':len(cf),'actual_R2_global':stats(a-truth),'actual_R21_global':stats(b-truth),'actual_R2_lip':stats(aa-u),'actual_R21_lip':stats(bb-u),'actual_native_pair_diffs_global':stats(b-a),'actual_native_pair_diffs_lip':stats(bb-aa)}
out['p95_global_delta_mm']=out['actual_R21_global']['p95_mm']-out['actual_R2_global']['p95_mm'];out['p95_lip_delta_mm']=out['actual_R21_lip']['p95_mm']-out['actual_R2_lip']['p95_mm']
out['scoped_gate']={'global_p95_increase_less_than_one_source_height_code':bool(out['p95_global_delta_mm']<=quant),'lip_p95_increase_less_than_one_source_height_code':bool(out['p95_lip_delta_mm']<=quant),'triangle_reduction_over_20_percent':d['triangle_reduction_fraction']>.20};(E/'actual-postselection-independent-source-shape.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
