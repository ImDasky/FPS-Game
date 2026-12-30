"""Measure actual authored OBJ triangle surfaces around genuine interior pore; not evaluated from source height field."""
from pathlib import Path
import json,numpy as np,hashlib
r=Path(__file__).resolve().parents[1];P=r/'production';E=r/'evidence'
def read(f):
 v=[];t=[]
 for l in f.read_text().splitlines():
  if l.startswith('v '):v.append([float(i)for i in l.split()[1:]])
  elif l.startswith('f '):t.append([int(i.split('/')[0])-1 for i in l.split()[1:]])
 return np.array(v)*1000,np.array(t)
def measure(v,F,x,y):
 t=v[F];hit=(t[:,:,0].min(1)<=x)&(t[:,:,0].max(1)>=x)&(t[:,:,1].min(1)<=y)&(t[:,:,1].max(1)>=y)
 for tri in t[hit]:
  q=tri[:,:2];mat=np.column_stack((q[0]-q[2],q[1]-q[2]));bc=np.linalg.solve(mat,np.array([x,y])-q[2]);a=np.r_[bc,1-bc.sum()]
  if min(a)>=-1e-8:return float(np.dot(a,tri[:,2]))
 raise ValueError([x,y])
rows=[]
for panel in [0,1]:
 f=P/f'SM_Bexley_CastFace_{panel}_Near.obj';v,F=read(f);inside=(v[:,0]>50)&(v[:,0]<750)&(v[:,1]>50)&(v[:,1]<1550);candidate=v[inside];center=candidate[candidate[:,2].argmin()]
 radial=[]
 for theta in np.linspace(0,2*np.pi,12,endpoint=False):
  row=[]
  for rad in [0,2,4,6,8,10,14,20,25,30]:
   x=center[0]+rad*np.cos(theta);y=center[1]+rad*np.sin(theta);row.append({'radius_mm':rad,'actual_z_mm':measure(v,F,x,y)})
  radial.append(row)
 ring=np.array([[q['actual_z_mm']for q in x]for x in radial]);ref=float(np.median(ring[:,-3:]));rows.append({'panel':panel,'actual_mesh_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'center_native_x_y_z_mm':center.tolist(),'actual_pore_depth_from_20_30mm_surrounding_ring_median_mm':ref-float(center[2]),'actual_surrounding_ring_z_mm':ref,'radial_actual_native_face_hits':len(radial)*len(radial[0]),'radial_rows':radial})
(E/'actual-native-pore-triangle-probes.json').write_text(json.dumps(rows,indent=2)+'\n');print([(a['panel'],a['actual_pore_depth_from_20_30mm_surrounding_ring_median_mm'])for a in rows])
