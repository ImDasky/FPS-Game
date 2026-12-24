"""Compare R4 to exact already-committed R3 binary/ASCII sources. Requires prior
candidate directory as argument; does not re-author or modify either revision."""
from pathlib import Path
import numpy as np,sys,json,hashlib
from PIL import Image
import author_ticket as core
D=Path(__file__).resolve().parents[1];B=Path(sys.argv[1]);j4=json.loads((D/'proof/source-build.json').read_text())['tiers'];j3=json.loads((B/'proof/source-build.json').read_text())['tiers']
def read(p):
 vs=[];ns=[];ts=[]
 for l in p.open():
  if l.startswith('v '):vs.append(list(map(float,l.split()[1:])))
  elif l.startswith('vn '):ns.append(list(map(float,l.split()[1:])))
  elif l.startswith('vt '):ts.append(list(map(float,l.split()[1:])))
 return np.array(vs),np.array(ns),np.array(ts)
rep={'parent_commit':'bbb530aef9921cd6dc3169a37f64d7fe69c85759','meshes':{},'textures':{}}
for tier,b,r in zip(('Near','Far'),j3,j4):
 v0,n0,t0=read(B/'production/meshes'/b['obj']);v1,n1,t1=read(D/'production/meshes'/r['obj']);u,v=core.samples(tier);mask=np.array([i for j in range(len(v)) for i in range(len(u)) if u[i]<=.965]) # converted below to linear point ids
 ids=np.array([j*len(u)+i for j in range(len(v)) for i in range(len(u)) if u[i]<=.965]);off0=len(v)*len(u);off1=r['paired_skin_vertices']
 idx0=np.r_[ids,ids+off0];idx1=np.r_[ids,ids+off1]
 dv=float(np.max(np.abs(v0[idx0]-v1[idx1])))*1e6;dn=float(np.max(np.abs(n0[idx0]-n1[idx1])));dt=float(np.max(np.abs(t0[idx0]-t1[idx1])))
 rep['meshes'][tier]={'num_unchanged_shell_positions_checked':len(idx0),'max_difference_protected_vertex_position_um':dv,'max_difference_protected_normal':dn,'max_difference_protected_uv':dt,'added_triangles':r['triangles']-b['triangles'],'total_triangles':r['triangles'],'protected_rest_interval_mm':[0,.965*77]};assert dv<.011 and dn<2e-7 and dt<2e-7
for file in (D/'production/textures').glob('*.png'):
 mode='L' if 'Roughness' in file.name else 'RGB';a=np.asarray(Image.open(B/'production/textures'/file.name).convert(mode)).astype(int);b=np.asarray(Image.open(file).convert(mode)).astype(int);delta=abs(a-b)
 delta=delta.max(2) if delta.ndim==3 else delta; changed=delta>0;mask=np.zeros_like(changed);mask[506:518,:]=True;mask[523:1013,9:41]=True
 rep['textures'][file.name]={'pixels_changed':int(changed.sum()),'outside_rim_and_distal_reverse':int((changed&~mask).sum()),'max_front_print_delta_srgb8_or_channel_value':int(delta[0:506,:].max()),'max_any_channel_delta':int(delta.max())};assert not (changed&~mask).any()
(D/'proof/revision-scope.json').write_text(json.dumps(rep,indent=2)+'\n');print(rep)
