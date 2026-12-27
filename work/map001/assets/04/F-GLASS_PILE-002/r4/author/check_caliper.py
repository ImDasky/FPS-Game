"""Independent measurements from real indexed Near OBJ pair data and the stored linear PNG, comparing the same original vessel grid to the prior revision. Quantization, metric thickness and geometry changes explicitly separated from optical coverage."""
from pathlib import Path
from PIL import Image
from scipy.ndimage import map_coordinates
import numpy as np,hashlib,json
from form import parts
P=Path(__file__).resolve().parents[1];old=P.parent/'Comber-R3';out=[]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def thickness(p,nu,nv):
 v=np.array([list(map(float,s.split()[1:]))for s in p.read_text().splitlines()if s.startswith('v ')]);vv=v[:2*(nu+1)*(nv+1)].reshape(nv+1,nu+1,2,3);return np.linalg.norm(vv[:,:,0]-vv[:,:,1],axis=-1)*1000
for k in parts:
 n=k['n'];nu,nv=k['grid'];p=P/f'production/meshes/Near_{n}.obj';o=old/f'production/meshes/Near_{n}.obj';truth=thickness(p,nu,nv);prior=thickness(o,nu,nv);im=np.asarray(Image.open(P/f'production/maps/{n}_WallCaliper.png'),dtype=float)*8/255;ys,xs=np.mgrid[0:nv+1,0:nu+1];u=.025+.948*xs/nu;v=.055+.675*ys/nv;sample=map_coordinates(im,[(1-v)*192-.5,u*192-.5],order=1,mode='nearest',prefilter=False)
 err=np.abs(sample-truth);diff=prior-truth;pos=np.unravel_index(np.argmax(diff),diff.shape);st={'name':n,'actual_vertex_pairs':truth.size,'source_vs_encoded_caliper_error_max_mm':float(err.max()),'source_vs_encoded_caliper_error_p95_mm':float(np.quantile(err,.95)),'old_vs_new_unchanged_low_and_near_sha':[sha(P/f'production/meshes/{t}_{n}.obj')==sha(old/f'production/meshes/{t}_{n}.obj')for t in ['Far','Near']],'maximum_local_optical_wall_loss_mm':float(diff.max()),'actual_old_new_mm_at_deepest_loss':[float(prior[pos]),float(truth[pos])],'mean_actual_mm':float(truth.mean())};out.append(st);assert err.max()<.15,st
(P/'proof/independent-caliper-sweep.json').write_text(json.dumps(out,indent=2)+'\n');print([(k['name'],round(k['maximum_local_optical_wall_loss_mm'],3),round(k['source_vs_encoded_caliper_error_max_mm'],3))for k in out])
