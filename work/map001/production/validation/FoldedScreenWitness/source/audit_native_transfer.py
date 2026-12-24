"""Independent welded geometry, UV, fold and seated head audit of the actual Godot native OBJ export. No map writes."""
from collections import Counter
from pathlib import Path
import hashlib,json,sys
import numpy as np
native,out=map(Path,sys.argv[1:3]);expected=json.loads((native/'native-witness.json').read_text());assert expected['pass']
def read(f):
 assert any(row['obj']==f.name and hashlib.sha256(f.read_bytes()).hexdigest()==row['sha256'] for row in expected['native_mesh_transfer'])
 v=[];uv=[];nn=[];tri=[]
 for s in f.read_text().splitlines():
  t=s.split();kind=t[0];field=t[1:]
  if kind=='v':v.append([float(x) for x in field])
  elif kind=='vt':uv.append([float(x) for x in field])
  elif kind=='vn':nn.append([float(x) for x in field])
  elif kind=='f':tri.append([int(x.split('/')[0])-1 for x in field])
 return np.array(v),np.array(uv),np.array(nn),np.array(tri)
def spatial(v,tri):
 w,inv=np.unique(np.round(v,7),axis=0,return_inverse=True);tw=inv[tri];edges=np.concatenate((tw[:,[0,1]],tw[:,[1,2]],tw[:,[2,0]]));und,n=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True);es=Counter(map(tuple,edges.tolist()));op=sum(es[(int(a),int(b))]!=es[(int(b),int(a))] for a,b in und)
 return {'welded_vertices':len(w),'edges':len(und),'triangles':len(tri),'euler_characteristic':len(w)-len(und)+len(tri),'edges_other_than_incidence_two':int(np.sum(n!=2)),'opposed_direction_failures':int(op)}
s,u,no,t=read(native/'native-shell.obj');h,hu,hn,ht=read(native/'native-heads.obj');q,qu,qn,qt=read(native/'native-pane.obj')
mesh=spatial(s,t);bad=spatial(s,t[1:]);assert mesh['edges_other_than_incidence_two']==mesh['opposed_direction_failures']==mesh['euler_characteristic']==0
assert bad['edges_other_than_incidence_two']==3 and bad['opposed_direction_failures']==3
def scale(v,u,t):
 p=v[t];uv=u[t];ds=p[:,1:]-p[:,0,None];us=uv[:,1:]-uv[:,0,None];det=np.linalg.det(us);assert np.all(abs(det)>1e-12)
 # Metric span distortion of developed coating UV, direct native triangle differentials.
 m=np.linalg.solve(us,ds)/.384;sg=np.linalg.svd(m,compute_uv=False);area=np.linalg.norm(np.cross(ds[:,0],ds[:,1]),axis=1)*.5;unit_error=np.maximum(abs(sg[:,0]-1.),abs(sg[:,1]-1.))
 return {'zero_uv_area':int(np.sum(abs(det)<=1e-12)),'surface_m2':float(area.sum()),'developed_relative_scale_p01_p50_p99_range_all_axes':np.percentile(sg,[1,50,99]).tolist(),'fraction_area_both_axes_within_5pct':float(area[unit_error<.05].sum()/area.sum()),'local_max_stretch_factor':float(sg.max()),'local_min_stretch_factor':float(sg.min())}
uv_res=scale(s,u,t);huv=scale(h,hu,ht)
# Transfer native shaft seats on both halves. No screw/thread mechanics asserted; heads are visual fastening cues.
nearface=float(s[:,2].max());base=float(h[:,2].min());assert 0.<nearface-base<.0001 and np.max(h[:,2])-nearface>.001
assert np.ptp(q[:,2]) < 1e-7
r={'scope':'actual native exports; exterior visual receiving witness, no target GPU/gameplay/collision/performance claims','native_receipt_sha256':hashlib.sha256((native/'native-witness.json').read_bytes()).hexdigest(),'welded_shell':mesh,'one_removed_real_triangle_negative':bad,'sheet_uv':uv_res,'head_uv':huv,'visual_head_base_overlap_m':nearface-base,'visual_head_protrusion_m':float(h[:,2].max()-nearface),'note':'The original folded sheet is a closed genus-one shell (real aperture). Head backs are intentionally embedded in that sheet and are not free-standing assets. Screen quad openness is a separate material-only transparency test.','pass':True}
out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
