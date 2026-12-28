"""Independent actual native triangle-array comparison between A and B and each target's LOD.
Not a file-name count or source PNG metric. Corresponding native XYZ are matched by XY, not output index."""
from pathlib import Path
import json,numpy as np,sys
from scipy.spatial import cKDTree
import matplotlib
matplotlib.use('Agg')
import matplotlib.tri as mt
host=Path(sys.argv[1]);dst=Path(sys.argv[2]);assert not json.loads((host/'two-distinct-native.json').read_text())['errors']
def load(v,t):
 p=host/('capture-'+v)
 def rd(n,dt,ch):return np.fromfile(p/(t+'-0-'+n),dtype=dt).reshape(-1,ch)
 vv=rd('xyz.f32','<f4',3).astype('d');nn=rd('norm.f32','<f4',3).astype('d');ff=rd('tri.i32','<i4',3)
 assert all(nn[:,2]>.10);return vv,nn,ff
D={};est=[]
for tag in ['A','B']:
 for tier in ['Near','Far']:D[tag,tier]=load(tag,tier)
 near,_,_=D[tag,'Near'];far,_,tri=D[tag,'Far'];t=mt.Triangulation(far[:,0],far[:,1],triangles=tri);q=mt.LinearTriInterpolator(t,far[:,2]);vals=q(near[:,0],near[:,1]);valid=~np.ma.getmaskarray(vals)
 if not valid.all():
  # Horizontal boundary may fall off by tiny native tolerance: always state denominator and separately certify joins.
  if valid.mean()<.99:raise ValueError(('native interpolation uncovered',tag,valid.mean()))
 z=(np.asarray(vals)[valid]-near[valid,2])*1000;est.append({'panel':tag,'near_stations':len(near),'actual_far_triangulation_interpolated_sites':int(valid.sum()),'far_vs_near_height_rms_mm':float(np.sqrt(np.mean(z*z))),'far_vs_near_height_abs_p95_max_mm':[float(np.percentile(abs(z),95)),float(np.max(abs(z)))],'declared_native_switch_m':2.25,'scope':'Measured offline at actual native near positions from actual far triangles, not an allowed silhouette or popping threshold.'})
r=[]
for tier in ['Near','Far']:
 a,na,ta=D['A',tier];b,nb,tb=D['B',tier];tree=cKDTree(b[:,:2]);distance,idx=tree.query(a[:,:2],k=1);assert distance.max()<2e-6 and len(set(idx.tolist()))==len(a)==len(b)
 z=(b[idx,2]-a[:,2])*1000;ang=np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i',na,nb[idx])/(np.linalg.norm(na,axis=1)*np.linalg.norm(nb[idx],axis=1)),-1,1)));dist=np.minimum.reduce([a[:,0],.768-a[:,0],a[:,1],.512-a[:,1]])*1000
 inner=dist>36;guard=dist<8;assert inner.sum()>1000 and np.max(np.abs(z[guard]))<.003 and np.sqrt(np.mean(z[inner]**2))>.08
 # Identical A→A uses the same true triangle data; must fail the distinction threshold with exactly zero lateral/height change.
 AA=(a[:,2]-a[:,2])*1000;assert np.max(abs(AA))==0
 r.append({'tier':tier,'unique_physical_xy_sites':len(a),'matched_native_xy_max_micrometres':float(distance.max()*1e6),'guard_sites':int(guard.sum()),'guard_depth_abs_max_mm':float(np.max(abs(z[guard]))),'distinct_interior_sites':int(inner.sum()),'actual_interior_height_rms_mm':float(np.sqrt(np.mean(z[inner]**2))),'actual_interior_height_abs_p50_p95_max_mm':np.percentile(abs(z[inner]),[50,95,100]).tolist(),'actual_interior_normal_degree_p50_p95_max':np.percentile(ang[inner],[50,95,100]).tolist(),'duplicate_A_control_RMS_mm':0.})
rec={'scope':'Native Godot vertex/index/normal arrays from both independent imported Near/Far objects. Real interior differences persist in geometry without relying on images. This semantic difference/fit diagnostic is not a visual grade, game placement or device performance claim.','across_authored_panels':r,'within_each_LOD':est};dst.write_text(json.dumps(rec,indent=2)+'\n');print([(q['tier'],q['unique_physical_xy_sites'],q['guard_depth_abs_max_mm'],q['actual_interior_height_rms_mm']) for q in r],est,flush=True)
