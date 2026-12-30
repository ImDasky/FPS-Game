"""Independently query actual baked OBJ faces (not raster or analytic shader). Real optical AND source-geometry-confirmed mineral crown probe list, actual physical dark mortar station coordinates. Check both Near and Far, source and authored targets; bounded representative plan."""
from pathlib import Path
import numpy as np,json,hashlib
from scipy.spatial import cKDTree
r=Path(__file__).resolve().parents[1];P=r/'production';E=r/'evidence';W=1560.;N=4;CELL=W/N;H=1024
plan=json.loads((E/'actual-source-selected-crown-probe-plan.json').read_text())
mesh={}
for iz in range(N):
 for ix in range(N):
  for tier in ['Near','Far']:
   p=P/f'SM_Rosewick_DryDash_{ix}_{iz}_{tier}.obj';v=[];f=[]
   for s in p.read_text().splitlines():
    if s.startswith('v '):v.append([float(x)*1000 for x in s.split()[1:]])
    elif s.startswith('f '):f.append([int(i.split('/')[0])-1 for i in s.split()[1:]])
   T=np.array(v)[np.array(f)];xz=T[:,:,[0,2]];mesh[ix,iz,tier]=(T,xz,cKDTree(xz.mean(1)))
def actual(p,t):
 x,z=(np.asarray(p,dtype=float)+.5)*W/H;T,q,tree=mesh[min(int(x/CELL),N-1),min(int(z/CELL),N-1),t]
 ids=tree.query([x,z],k=min(44,len(T)))[1]
 def check(ids):
  A=q[ids,0]-q[ids,2];B=q[ids,1]-q[ids,2];C=np.array([x,z])-q[ids,2];det=A[:,0]*B[:,1]-A[:,1]*B[:,0];u=(C[:,0]*B[:,1]-C[:,1]*B[:,0])/det;v=(A[:,0]*C[:,1]-A[:,1]*C[:,0])/det;w=1-u-v;m=(u>=-1e-7)&(v>=-1e-7)&(w>=-1e-7)
  if m.any():
   k=np.flatnonzero(m)[0];tt=T[ids[k]];return float(u[k]*tt[0,1]+v[k]*tt[1,1]+w[k]*tt[2,1])
  return None
 value=check(ids)
 if value is None:
  ids=np.flatnonzero((q[:,:,0].min(1)<=x+1e-7)&(q[:,:,0].max(1)>=x-1e-7)&(q[:,:,1].min(1)<=z+1e-7)&(q[:,:,1].max(1)>=z-1e-7));assert len(ids)
  value=check(ids)
 assert value is not None,(p,t)
 return value
rows=[]
for f in plan['selected']:
 c=f['pixel_center'];ring=f['actual_dark_mortar_ring_pixels'];a=actual(c,'Near')-np.mean([actual(q,'Near')for q in ring]);b=actual(c,'Far')-np.mean([actual(q,'Far')for q in ring]);rows.append({'component':f['source_component'],'actual_center_px':c,'actual_dark_mortar_ring_px':ring,'source_dia_mm':f['dia_mm'],'source_positive_crown_mm':f['genuine_source_crown_minus_ring_mm'],'source_smoothed_base_crown_mm':f['actual_base_field_crown_minus_ring_mm'],'authored_target_crown_mm':f['actual_authored_field_crown_minus_ring_mm'],'actual_native_near_crown_mm':float(a),'actual_native_far_crown_mm':float(b),'actual_near_minus_authored_mm':float(a-f['actual_authored_field_crown_minus_ring_mm']),'planar_no_aggregate_negative_mm':0.})
near=np.array([q['actual_native_near_crown_mm']for q in rows]);far=np.array([q['actual_native_far_crown_mm']for q in rows]);src=np.array([q['source_smoothed_base_crown_mm']for q in rows]);target=np.array([q['authored_target_crown_mm']for q in rows])
def hist(v):return [float(x)for x in np.percentile(v,[0,5,25,50,75,95,100])]
out={'scope':'Actual source-authored mineral dry-dash positive core and dark binder ring, deterministic 320 representative source-positive mineral grain components. Native query uses exact actual baked OBJ faces and barycentric interpolation. Original donor floor photo adapted explicitly not original wall scan. Geometry sampled at same real source coordinates.', 'actual_selected_pairs':len(rows),'near_positive_fraction':float(np.mean(near>0)),'far_positive_fraction':float(np.mean(far>0)),'actual_native_near_crown_minus_ring_mm_quantiles':hist(near),'actual_native_far_crown_minus_ring_mm_quantiles':hist(far),'actual_source_baseline_crown_quantiles_mm':hist(src),'authored_actual_target_crown_quantiles_mm':hist(target),'actual_native_near_minus_authored_p95_abs_mm':float(np.percentile(abs(near-target),95)),'actual_native_near_retains_additional_crown_positive_over_base_fraction':float(np.mean(near>src)),'actual_near_minus_source_baseline_mm_quantiles':hist(near-src),'actual_sample_data':rows}
(E/'actual-native-mineral-crown-probes.json').write_text(json.dumps(out,indent=2)+'\n');print({k:v for k,v in out.items()if k!='actual_sample_data'})
