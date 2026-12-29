"""Independent dense real output profile comparison R4 vs R4.1; all unchanged bodies proved separately. Same q/s parametric plan, sample both already emitted complete native LODs."""
import numpy as np,sys,json
from pathlib import Path
# Load only already-authored rays / mapping definitions from the independent emitted-GLB test; its CLI is not executed here.
source=Path(__file__).with_name('probe_actual_raised_mortar.py').read_text();exec(source.split('r=Path(sys.argv[1]);')[0],globals())
old,new=map(Path,sys.argv[1:3]);a=old/'production';b=new/'production';assert (a/'HenshawCorner-Near.glb').read_bytes()==(b/'HenshawCorner-Near.glb').read_bytes()
oldgeo=read(a/'HenshawCorner-Far.glb');newgeo=read(b/'HenshawCorner-Far.glb');o=make_rays(oldgeo[1]);n=make_rays(newgeo[1]);st=make_rays(newgeo[0]);seams=np.r_[1.,2.,2+np.sqrt(8)/3,2+2*np.sqrt(8)/3,S[2],S[2]+1.]
rows=[]
for s in seams:
 for q in np.unique(np.r_[np.linspace(.0002,.1998,183),np.linspace(.0002,.04,183)]):
  at=xz(q,s+.00025);z0=o(at);z1=n(at);ref=min(st(xz(q,s-.013)),st(xz(q,s+.013)));assert np.isfinite([z0,z1,ref]).all()
  rows.append((float(z0-z1),float(z1-ref)))
v=np.asarray(rows);assert max(abs(v[:,0]))<.0025;assert max(v[:,1])<-.003
out={'input':'exact emitted complete R4 and R4.1 GLB, unchanged whole Near byte identity','dense_independent_mortar_ray_pairs':len(v),'maximum_actual_height_delta_m':float(max(abs(v[:,0]))),'minmax_new_mortar_undershoot_m':[float(v[:,1].min()),float(v[:,1].max())],'actual_old_far_joint_triangles':len(oldgeo[1]),'actual_new_far_joint_triangles':len(newgeo[1]),'reduction_of_far_mortar_only':1-len(newgeo[1])/len(oldgeo[1]),'unchanged_near_full_native_bytes':(a/'HenshawCorner-Near.glb').stat().st_size}
(new/'evidence/dense-independent-far-joint-reduction.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
