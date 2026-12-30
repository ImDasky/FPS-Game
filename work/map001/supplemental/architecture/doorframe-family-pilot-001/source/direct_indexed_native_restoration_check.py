"""Separately named diagnostic: float64 ray against actual decoded indexed native visual-surface triangles (Mesh.surface_get_arrays), separately from Mesh.get_faces native collision source, plus before/after PhysicsServer consistency.
Frozen gates: authored physical x=-0.25mm ±0.01mm (unchanged actual receiver), wrong physical delta=20mm ±0.01mm,
actual source/transform and original/restored physics hit equality within 0.01mm. Does not supersede original 0.05mm PhysicsServer absolute failed checks.
"""
import numpy as np,json,sys
from pathlib import Path
D=Path(sys.argv[1]);s=json.loads(D.read_text());out={};failed=[]
for id,r in s.items():
 for t in ['Near','Far']:
  k=id+' '+t;rr={}
  for label in ['before','wrong','restored']:
   rec=r[label];a=rec['layers'][t];p=np.array(a['actual_indexed_native_visual_triangle_vertices'],float).reshape(-1,3,3)+np.array(rec['draft_transform_position']);origin=np.array(rec['start']);end=np.array(rec['end']);direction=end-origin;ev=p[:,1]-p[:,0];ew=p[:,2]-p[:,0]
   cross=np.cross(np.broadcast_to(direction,ev.shape),ew);det=np.einsum('ij,ij->i',ev,cross);mask=np.abs(det)>1e-13;inv=np.divide(1.,det,out=np.zeros_like(det),where=mask);q=origin-p[:,0];u=np.einsum('ij,ij->i',q,cross)*inv;qc=np.cross(q,ev);v=np.einsum('j,ij->i',direction,qc)*inv;d=np.einsum('ij,ij->i',ew,qc)*inv;mask&=(u>=-1e-10)&(v>=-1e-10)&(u+v<=1+1e-10)&(d>=0)&(d<=1)
   assert mask.any();hit=origin+direction*min(d[mask]);actual=hit[0]-rec['original_x'];expected=.01975 if label=='wrong'else -.00025
   phy=a['physics_hit'][0]-rec['original_x'];rr[label]={'native_direct_x_m':actual,'expected_x_m':expected,'direct_abs_error_m':abs(actual-expected),'physics_x_m':phy,'actual_physics_minus_native_m':phy-actual,'direct_pass':abs(actual-expected)<1e-5}
  same=abs(rr['before']['physics_x_m']-rr['restored']['physics_x_m'])<1e-5 and abs(rr['before']['native_direct_x_m']-rr['restored']['native_direct_x_m'])<1e-5
  ok=same and all(x['direct_pass'] for x in rr.values());out[k]={'checks':rr,'before_restored_same_pass':same,'pass':ok}
  if not ok:failed.append(k)
Path(sys.argv[2]).write_text(json.dumps({'scope':__doc__,'checks':out,'failed':failed},indent=2,default=lambda o:o.item())+'\n');print('DIRECT NATIVE RESTORATION',len(out)-len(failed),'/',len(out));sys.exit(bool(failed))
