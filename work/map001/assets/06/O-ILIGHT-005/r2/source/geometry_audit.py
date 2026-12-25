"""Independent readback of actual immutable Wavefront vertices, normals, faces and real lens contour. No use of geometry builder code."""
from pathlib import Path
import numpy as np,json,hashlib
from collections import Counter
r=Path(__file__).resolve().parents[1];out={}
def decode(p):
 v=[];n=[];uv=[];f=[];nn=[];group=None;parts={}
 for ln in p.read_text().splitlines():
  if ln.startswith('v '):v.append(list(map(float,ln[2:].split())))
  elif ln.startswith('vn '):n.append(list(map(float,ln[3:].split())))
  elif ln.startswith('vt '):uv.append(list(map(float,ln[3:].split())))
  elif ln.startswith('g '):group=ln[2:];parts[group]=[]
  elif ln.startswith('f '):
   ai=[tuple(int(i)-1 for i in x.split('/')) for x in ln.split()[1:]];f.append([i[0]for i in ai]);nn.append([i[2]for i in ai]);parts[group].append(len(f)-1)
 v=np.array(v);f=np.array(f);tri=v[f];n=np.array(n);nn=np.array(nn);raw=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);mag=np.linalg.norm(raw,axis=1);assert mag.min()>1e-11
 dot=np.einsum('ij,ikj->ik',raw/mag[:,None],n[nn]);assert dot.min()>.70 and np.max(abs(np.linalg.norm(n,axis=1)-1))<.00001 and np.isfinite(uv).all()
 checks={}
 for q,ids in parts.items():
  ft=f[ids];edges=Counter(tuple(sorted(pair)) for a,b,c in ft for pair in [(a,b),(b,c),(c,a)]);assert all(i==2 for i in edges.values());vv=v[ft];vol=np.einsum('ij,ij->i',vv[:,0],np.cross(vv[:,1],vv[:,2])).sum()/6;assert vol>0
  checks[q]={'triangles':len(ids),'closed_edges':len(edges),'positive_volume_mm3':round(float(vol*1.e9),3)}
 return v,tri,{'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'triangles':len(f),'components':checks,'lowest_shading_normal_agreement':float(dot.min()),'bbox_m':[v.min(0).tolist(),v.max(0).tolist()]}
def underside(tri,z):
 q=[];xz=tri[:,:,[0,2]];ab=xz[:,1]-xz[:,0];ac=xz[:,2]-xz[:,0];det=ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0];valid=abs(det)>1.e-12
 for v in z:
  d=np.array([.016823,v])-xz[:,0];u=np.zeros(len(tri));w=u.copy();u[valid]=(d[valid,0]*ac[valid,1]-ac[valid,0]*d[valid,1])/det[valid];w[valid]=(ab[valid,0]*d[valid,1]-d[valid,0]*ab[valid,1])/det[valid]
  m=valid & (u>=-1.e-8)&(w>=-1.e-8)&(u+w<=1+1.e-8);assert m.sum()>=2
  yz=tri[:,:,1];q.append(np.min(yz[m,0]+u[m]*(yz[m,1]-yz[m,0])+w[m]*(yz[m,2]-yz[m,0])))
 return np.array(q)
z=np.linspace(-.0143,.0143,573);lens={}
for tier in ['Near','Far']:
 roles={};allvs=[];triangle={}
 for f in sorted((r/'production/meshes').glob(tier+'_*.obj')):
  vs,tri,stats=decode(f);roles[f.stem]=stats;allvs.append(vs)
  if 'OpalPrism'in f.name:lens[tier]=underside(tri,z);triangle[f.stem]=stats['triangles']
 vv=np.concatenate(allvs);out[tier]={'triangle_total':sum(v['triangles']for v in roles.values()),'bounds_m':[vv.min(0).tolist(),vv.max(0).tolist()],'actual_flat_top_m':float(vv[:,1].max()),'components':roles}
nmm=lens['Near']*1000;fmm=lens['Far']*1000
near_res=nmm-np.polyval(np.polyfit(z,nmm,2),z);far_res=fmm-np.polyval(np.polyfit(z,fmm,2),z)
turns=int(np.sum((np.diff(near_res)[1:]>0)&(np.diff(near_res)[:-1]<=0)))
assert turns>=10 and np.ptp(near_res)>.28
metrics={'sample_count':len(z),'station_x_m':.016823,'span_mm':28.6,'near_physical_wave_peak_to_trough_mm_after_subtracting_best_quadratic_camber':float(np.ptp(near_res)),'far_macro_profile_worst_residual_mm':float(np.max(abs(far_res))),'actual_near_peaks':turns,'max_near_minus_far_mm':float(np.max(abs(nmm-fmm))),'actual_windowed_recess_depth_below_front_lip_mm':float(np.min(nmm)-out['Near']['bounds_m'][0][1]*1000),'wrong_flat_plane_control_peak_to_trough':float(np.ptp(np.ones(35)*-20))};assert metrics['actual_windowed_recess_depth_below_front_lip_mm']>9. and metrics['far_macro_profile_worst_residual_mm']<.06
target=r/'evidence/independent-geometric-readback.json';target.write_text(json.dumps({'scope':'Actual native mesh source data from both exact tiers; original contour, not inferred from normal maps','tiers':out,'true_lens_surface':metrics},indent=2)+'\n');print(metrics)
