"""Read-only diagnostic of actual written smoothed facade triangle projections.
No geometry or image modifications. Invoke: python diagnose_contour_triangles.py <R1 near OBJ> <R2 near OBJ> <amberley|northwick>.
A projection angle <10 degrees is a triangulation needle candidate, not automatically an image artifact or failed design.
A large face slope is often physically required for deep mortar; don't globally flatten source.
"""
import sys,json,hashlib
from pathlib import Path
import numpy as np
def analyze(path,name):
 path=Path(path);vs=[];ff=[];front=False
 for line in path.read_text().splitlines():
  if line.startswith('v '):vs.append(list(map(float,line.split()[1:])))
  elif line=='s 1':front=True
  elif line=='s off':front=False
  elif front and line.startswith('f '):ff.append([int(s.split('/')[0])-1 for s in line.split()[1:]])
 v=np.array(vs);f=np.array(ff)
 if name=='amberley':
  v[:,0]-=.7; x=(v[:,0]-v[:,2])/np.sqrt(2);q=(v[:,0]+v[:,2])/np.sqrt(2);v[:,0]=x;v[:,2]=q
 T=v[f];e=np.roll(T,1,1)-T;e2=e[:,:,:2];g=np.linalg.norm(e2,axis=2)
 dot=(e2*np.roll(e2,-1,1)).sum(2);ca=-dot/(g*np.roll(g,-1,1));angle=np.min(np.degrees(np.arccos(np.clip(ca,-1,1))),axis=1)
 cr=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);cp=cr/np.linalg.norm(cr,axis=1)[:,None];slope=np.degrees(np.arccos(np.clip(abs(cp[:,2]),0,1)))
 edges={};di=[]
 for i,(a,b,c) in enumerate(f):
  for j,k in [(a,b),(b,c),(c,a)]:
   z=tuple(sorted((j,k)))
   if z in edges:di.append(np.degrees(np.arccos(np.clip(np.dot(cp[i],cp[edges.pop(z)]),-1,1))))
   else:edges[z]=i
 def pct(a,p):return np.percentile(a,p).round(4).tolist()
 return {"sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"file":path.name,"smoothed_front_triangles":len(f),"projected_min_angle_deg_percentiles_0_1_5_50":pct(angle,[0,1,5,50]),"projected_slivers_below_10deg":int((angle<10).sum()),"surface_slope_deg_percentiles_50_95_99_100":pct(slope,[50,95,99,100]),"surface_slope_over_60deg_faces":int((slope>60).sum()),"both_sliver_and_steep_faces":int(((angle<10)&(slope>60)).sum()),"interior_adjacent_face_pairs":len(di),"adjacency_dihedral_deg_percentiles_50_95_99_100":pct(di,[50,95,99,100]),"interior_pair_dihedral_over_75deg":int((np.asarray(di)>75).sum())}
if __name__=='__main__':
 print(json.dumps({"scope":"Actual OBJ geometry-only analysis, no pseudo screenshot or artifact localization.","asset":sys.argv[3],"original":analyze(sys.argv[1],sys.argv[3]),"revised":analyze(sys.argv[2],sys.argv[3]),"interpretation":"Unconstrained contour Delaunay introduces narrow projected triangles and steeper slopes; strong failure candidate, not proven per-image-pixel causation. Keep real depth and same source. Next controlled geometry revision should deduplicate close contour sites and constrain refinement with a minimum-angle or local shape criterion. Preserve reference and true positive physical mortar relief rather than blanket smoothing. No new geometry generated under current verified storage constraint."},indent=2))
