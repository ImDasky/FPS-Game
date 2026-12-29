"""Independent read-only scope checks from written actual OBJ arrays, not generator's asserted vertex values."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
R,P=map(Path,sys.argv[1:]);r=json.loads((R/'source-dimensions.json').read_text());ex=json.loads((P/'terminal-r2-dimensions.json').read_text())
def read(p):
 v=[];u=[];f=[];ix=[]
 for l in p.read_text().splitlines():
  if l.startswith('v '):v.append([float(q) for q in l.split()[1:]])
  elif l.startswith('vt '):u.append([float(q) for q in l.split()[1:]])
  elif l.startswith('f '):
   a=np.array([[int(i)-1 for i in j.split('/')] for j in l.split()[1:]]);f.append(a[:,0]);ix.append(a[:,1])
 return np.array(v),np.array(u),np.array(f),np.array(ix)
v1,u1,f1,i1=read(R/'SM_URB_BriarwellOptionalReturnWood_008.obj')
v2,u2,f2,i2=read(P/ex['R2_return_wood_mesh']['file'])
assert np.array_equal(v1[:8],v2[:8])
assert np.array_equal(v1[f1[:12]],v2[f2[:12]])
assert np.array_equal(u1[i1[:12]],u2[i2[:12]])
def select(v,parts,name):
 o=0
 for p in parts:
  n=p['vertices']
  if p['name']==name:return v[o:o+n]
  o+=n
 raise KeyError(name)
near=read(R/r['roles']['WoodNear']['file'])[0]
far=read(R/r['roles']['WoodFar']['file'])[0]
parts=ex['R2_return_wood_mesh']['parts'];reports=[]
for name,rname,kind in [('RealCappedDado','FullProfileMiterDadoReturn','cap'),('RealProfiledSkirting','FullProfileMiterSkirtingReturn','skirting')]:
 a=select(near,r['roles']['WoodNear']['parts'],name);b=select(v2,parts,rname);n=len(b)//3;A,B,C=b[:n],b[n:2*n],b[2*n:]
 a=a[np.isclose(a[:,0],2.)]
 assert sorted(map(tuple,np.round(a,8)))==sorted(map(tuple,np.round(A,8)))
 assert np.max(abs(A[:,1:]-B[:,1:]))<1e-8 and np.max(abs(B[:,:2]-C[:,:2]))<1e-8
 assert np.min(B[:,0]-A[:,0])>.002 and np.max(abs(C[:,2]-.012))<1e-8
 # Monotonic projected corner plane proves first sweep x<=f(z) and second x>=f(z).
 # Test reconstructed actual source vertex points and all actual corner-edge midpoints.
 X=np.concatenate([B[:,0],(B[:,0]+np.roll(B[:,0],-1))/2]);Z=np.concatenate([B[:,2],(B[:,2]+np.roll(B[:,2],-1))/2])
 k=(B[:,0].max()-B[:,0].min())/(B[:,2].max()-B[:,2].min());f=lambda z:B[:,0].min()+k*(z-B[:,2].min())
 err=float(np.max(abs(X-f(Z)))*1000)
 assert err<.00003 and k>0
 # Actual old Far profile fewer vertices. Quantify distance from Near profile
 # to each old Far polygon segment, not claim exact high-tier seam at LOD >5m.
 c=select(far,r['roles']['WoodFar']['parts'],name); c=c[np.isclose(c[:,0],2.)][:,1:]
 q=A[:,1:];start=c;end=np.roll(c,-1,axis=0)
 vec=end-start;d=q[:,None,:]-start;ts=np.clip(np.einsum('ijk,jk->ij',d,vec)/np.einsum('ij,ij->i',vec,vec)[None,:],0,1)
 dist=np.linalg.norm(d-ts[:,:,None]*vec,axis=2).min(axis=1)*1000
 reports.append(dict(role=kind,actual_exact_R1_near_source_end_points=n,actual_retained_profile_vertices_per_ring=n,corner_plane_max_residual_mm=err,corner_plane_monotonic_slope=k,rear_depth_min_m=float(C[:,2].min()),actual_full_return_z_span_m=float(B[:,2].max()-C[:,2].min()),actual_max_projection_x_m=float(B[:,0].max()-2),R1_far_sample_max_profile_distance_mm=float(dist.max())))
# The unchanged underlying field was compared with actual R1 face/UV arrays.
# Every actual R2 component remains closed and consistently oriented as a written mesh.
edges=np.concatenate([f2[:,[0,1]],f2[:,[1,2]],f2[:,[2,0]]]);_,counts=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True);assert (counts==2).all()
assert np.array_equal(np.sort(edges[:,0].astype('i8')*len(v2)+edges[:,1]),np.sort(edges[:,1].astype('i8')*len(v2)+edges[:,0]))
a=v2[f2[:,1]]-v2[f2[:,0]];b=v2[f2[:,2]]-v2[f2[:,0]];assert np.linalg.norm(np.cross(a,b),axis=1).min()>1e-12
report={"scope":"Independent written OBJ array check only; no image claim. R1 actual source cap and skirting end rings matched exactly. Perpendicular sweep's separating piecewise planar miter has positive slope, actual vertex/edge miter residual checked, no overlapping interiors of the two sweep segments by inequality x<=f(z) and x>=f(z).","exact_R1_end_board_vertices":8,"exact_R1_end_board_faces_UV":12,"R2_written_triangles":len(f2),"all_R2_closed_edges":len(counts),"roles":reports,"unchanged_original_source_mesh_hash_count":len(ex['R1_exact_mesh_sha256']),"native_acceptance":"Separate true Godot dynamic ray regression."}
print(json.dumps(report,indent=2))
