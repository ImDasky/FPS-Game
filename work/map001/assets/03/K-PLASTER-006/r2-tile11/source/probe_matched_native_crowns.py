"""Actual registered selected source crowns vs original real dark mortar stations. Independent direct actual emitted face queries, not retriangulation. R1 and R2 same selected prior plan; only complete inside tile comparisons."""
from pathlib import Path
import json,hashlib,sys,numpy as np
r=Path(__file__).resolve().parents[1];r1=Path(sys.argv[1]).resolve();p1=r1/'production'; planf=r1/'evidence/actual-source-selected-crown-probe-plan.json'; plan=json.loads(planf.read_text());H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();W=1560.; dim=1024

def mesh(p):
 lines=p.read_text().splitlines();v=np.array([[float(k)*1000 for k in l.split()[1:]]for l in lines if l.startswith('v ')]);f=np.array([[int(k.split('/')[0])-1 for k in l.split()[1:]]for l in lines if l.startswith('f ')]);return v[f]

def actual(T,xy):
 q=T[:,:,[0,2]];A=q[:,0]-q[:,2];B=q[:,1]-q[:,2];C=np.array(xy)-q[:,2];det=A[:,0]*B[:,1]-A[:,1]*B[:,0];u=(C[:,0]*B[:,1]-C[:,1]*B[:,0])/det;v=(A[:,0]*C[:,1]-A[:,1]*C[:,0])/det;w=1-u-v;idx=np.flatnonzero((u>=-1e-7)&(v>=-1e-7)&(w>=-1e-7));assert len(idx);k=idx[0];return float(u[k]*T[k,0,1]+v[k]*T[k,1,1]+w[k]*T[k,2,1])
M=[mesh(p1/'SM_Rosewick_DryDash_1_1_Near.obj'),mesh(r/'production/SM_Rosewick_DryDash_1_1_Near_R2.obj')];rows=[]
for f in plan['selected']:
 c=np.array(f['pixel_center']); q=np.array(f['actual_dark_mortar_ring_pixels']);xy=(np.vstack([c,q])+.5)*W/dim
 if not np.all((xy>=390)&(xy<=780)):continue
 vals=[np.array([actual(t,k)for k in xy])for t in M]; dif=[float(v[0]-np.mean(v[1:]))for v in vals]; target=float(f['actual_authored_field_crown_minus_ring_mm']);rows.append({'source_component':f['source_component'],'actual_source_centre_pixel':c.tolist(),'actual_dark_ring_pixels':q.tolist(),'r1_actual_native_crown_minus_real_ring_mm':dif[0],'r2_actual_native_crown_minus_real_ring_mm':dif[1],'exact_unchanged_actual_authored_target_mm':target,'r1_centre_mm':float(vals[0][0]),'r2_centre_mm':float(vals[1][0])})
a=np.array([[q[k]for k in ['r1_actual_native_crown_minus_real_ring_mm','r2_actual_native_crown_minus_real_ring_mm','exact_unchanged_actual_authored_target_mm']]for q in rows]);out={'scope':'All prior 320 actual source-positive annotated crown dark-ring pairs that lie entirely within this single tile, no cherry picking beyond geometry coverage. Actual decoded emitted triangle faces queried at identical coordinates.','prior_source_plan_sha256':H(planf),'actual_pairs_inside_tile':len(rows),'actual_centre_max_diff_mm':max(abs(q['r1_centre_mm']-q['r2_centre_mm'])for q in rows),'R1_and_R2_positive_fractions':[float((a[:,k]>0).mean())for k in [0,1]],'R1_R2_target_actual_median_mm':[float(np.median(a[:,k]))for k in [0,1,2]],'R1_R2_p95_target_abs_mm':[float(np.percentile(abs(a[:,k]-a[:,2]),95))for k in [0,1]],'rows':rows}; (r/'evidence/actual-matched-native-real-mineral-crown-rings.json').write_text(json.dumps(out,indent=2)+'\n');print({k:v for k,v in out.items()if k!='rows'})
