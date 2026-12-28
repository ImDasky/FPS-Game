"""Compare the two actual displacement-authored near cast piers with a flat-height negative control. Original physical surfaces are retained; this merely builds the negative witness."""
import numpy as np,json,sys,hashlib
from pathlib import Path
from PIL import Image
import geometry as g
r=g.R;fp=Path(sys.argv[1]);src=np.asarray(Image.open(fp),np.float32)/65535.;out={}
for i in range(2):
 g.H=src;p=g.pier(i,False);v,faces,nn,rec=p.inspect();g.H=np.zeros_like(src)+.49;pc=g.pier(i,False);c,f0,n0,r0=pc.inspect();assert np.array_equal(faces,f0)
 # Convert to pier-local mm rather than confusing the tangent and radial world axes.
 q=g.local(v*1000.,p.angle);h=g.local(c*1000.,p.angle);delta=q-h;occupied=(abs(delta[:,0])>.02);foot=h[:,1]<14.;crown=h[:,1]>362
 out[str(i)]={'vertices':len(q),'triangles':len(faces),'vertices_above_20microns':int(occupied.sum()),'displacement_mm_1_50_99':np.percentile(delta[:,0],[1,50,99]).tolist(),'peak_mm':float(np.max(abs(delta[:,0]))),'max_radial_or_vertical_change_mm':float(np.max(abs(delta[:,1:]))),'max_seating_or_sole_motion_mm':float(np.max(abs(delta[foot|crown,:]))),'topology_identical_to_control':True}
 assert occupied.sum()>500 and .15<out[str(i)]['peak_mm']<.55 and out[str(i)]['max_radial_or_vertical_change_mm']<.001 and out[str(i)]['max_seating_or_sole_motion_mm']<.001,out[str(i)]
(r/'proof/registered-relief.json').write_text(json.dumps({'stock_sha256':hashlib.sha256(fp.read_bytes()).hexdigest(),'scope':'Registered Concrete040 scan displacement only on formed near sides. It does not alter the floor or bearing interfaces; microcaps/means do not imply a high-end art grade.','observed':out},indent=2)+'\n');print(out)
