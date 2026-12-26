"""Independent native black-box check: same complete triangles, semantically grouped; true UV area in every face."""
from pathlib import Path
import sys,numpy as np,json,hashlib
r2,r3,o=map(Path,sys.argv[1:]);h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def inspect(d,tier):
 j=json.loads((d/(tier+'.json')).read_text());out={};computed={}
 for s in j:
  p=np.asarray(s['p']);u=np.asarray(s['uv']);ii=np.asarray(s['indices']);uv=u[ii];delta1=uv[:,1]-uv[:,0];delta2=uv[:,2]-uv[:,0];area=np.abs(delta1[:,0]*delta2[:,1]-delta1[:,1]*delta2[:,0]);key=s['role']
  # Convert actual native positions to an immutable per-triangle cyclic key. Native may split or
  # reorder vertices when the cut's UV/normal seam changes; that is not a physical point change.
  q=np.rint(p*1.e8).astype('i8');tri=q[ii];tri=[tuple(sorted(tuple(v.tolist()) for v in item)) for item in tri];computed[key]=hashlib.sha256(repr(sorted(tri)).encode('ascii')).hexdigest()
  out[key]={'triangles':len(ii),'degenerate_uv_area':int(np.sum(area<=1e-13)),'minimum_double_uv_area':float(area.min()),'triangle_position_hash_10nm':computed[key]}
 return out,computed
ans={}
for t in ('near','far','bonded_control'):
 old,oldk=inspect(r2,t);new,newk=inspect(r3,t)
 assert oldk==newk,t
 assert all(v['degenerate_uv_area']==0 for v in new.values()),(t,{k:v['degenerate_uv_area'] for k,v in new.items()})
 assert sum(v['degenerate_uv_area'] for v in old.values())>300
 ans[t]={'native_geometry_unchanged_at_10nm_per_original_triangle':True,'collapsed_on_R2':sum(v['degenerate_uv_area'] for v in old.values()),'collapsed_on_R3':sum(v['degenerate_uv_area'] for v in new.values()),'old_breakdown':old,'corrected':new}
j={'id':'K-PLASTER-004 R3','cause':'R2 projected wall UVs onto vertical torn sidewalls, so there was zero UV area on these real physical faces. R3 locally unwraps their arc length and true coating thickness. The original face material images, contours, lift and physical thickness have not moved.','readbacks':ans};o.write_text(json.dumps(j,indent=2)+'\n');print(h(o),[(k,v['collapsed_on_R2'],v['collapsed_on_R3']) for k,v in ans.items()])
