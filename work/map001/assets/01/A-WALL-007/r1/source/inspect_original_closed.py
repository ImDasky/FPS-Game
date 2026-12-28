"""Independent source checks: count true components, signed solid volume, winding/manifold topology,
UV face collapse and Euler topology. The continuous exterior wall must have exactly two actual holes."""
from pathlib import Path
import json,sys,collections,hashlib
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
w=Path(sys.argv[1]);ex={};output={};ok=True
for fn in sorted((w/'native').glob('*.obj')):
 n=fn.stem.split('Ridgemere',1)[1].replace('_LOD1','').removesuffix('_007');tier='Far' if '_LOD1' in fn.name else 'Near';v=[];u=[];t=[];s=[]
 for line in fn.open():
  k=line.split()
  if k[0]=='v':v.append([float(x) for x in k[1:]])
  elif k[0]=='vt':u.append([float(x) for x in k[1:]])
  elif k[0]=='f':
   ids=[[int(i)-1 for i in x.split('/')] for x in k[1:]];t.append([b[0] for b in ids]);s.append([b[1] for b in ids])
 V=np.array(v);T=np.array(t);P=V[T];U=np.array(u)[np.array(s)];area=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)*.5;uv=np.abs((U[:,1,0]-U[:,0,0])*(U[:,2,1]-U[:,0,1])-(U[:,1,1]-U[:,0,1])*(U[:,2,0]-U[:,0,0]))*.5
 E=np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);ed,counts=np.unique(np.sort(E,axis=1),return_counts=True,axis=0)
 dirs=collections.Counter((int(x),int(y)) for x,y in E);wrong=sum(dirs[(int(a),int(b))]!=dirs[(int(b),int(a))] for a,b in ed)
 nc,lab=connected_components(coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(len(V),len(V))),directed=False)
 volumes={};topos={}
 for i in range(nc):
  target=lab[T[:,0]]==i;pts=P[target];origin=pts[0][0];pts=pts-origin;volumes[i]=float(np.einsum('ij,ij->i',pts[:,0],np.cross(pts[:,1],pts[:,2])).sum()/6);vert=np.count_nonzero(lab==i);edges=np.count_nonzero(lab[ed[:,0]]==i);topos[i]=int(vert-edges+target.sum())
 expect=1 if n=='PiercedRenderedShell' else (2 if n in ['TwinWeatherSills','OffsetWeatherHeads','TwinRebatedLiners'] else 4)
 Eexpect=-2 if n=='PiercedRenderedShell' else (0 if n in ['SetbackSashLeaves','TwinRebatedLiners','FourRebatedWeathergaskets'] else 2)
 good=bool(nc==expect and min(volumes.values())>0 and np.all(counts==2) and wrong==0 and min(area)>1e-12 and min(uv)>1e-13 and set(topos.values())=={Eexpect})
 output[tier+'/'+n]={'pass':good,'face_count':len(T),'position_count':len(V),'edge_count':len(ed),'nonmanifold_edges':int(sum(counts!=2)),'contradictory_winding_edges':int(wrong),'min_triangle_area_m2':float(min(area)),'min_uv_triangle_area':float(min(uv)),'closed_physical_solids':int(nc),'signed_volumes_m3':volumes,'euler_per_solid':topos,'source_SHA256':hashlib.sha256(fn.read_bytes()).hexdigest()}
 ex[tier+'/'+n]=len(T);ok=ok and good
(w/'checks/original-independent-topology.json').write_text(json.dumps({'asset':'A-WALL-007','pass':bool(ok),'roles':output},indent=2)+'\n');(w/'fixtures/expected-native.json').write_text(json.dumps(ex,indent=2)+'\n');print('RIDGEMERE editable actual meshes',ok,[(k,v['pass'],v['nonmanifold_edges'],v['contradictory_winding_edges'],min(v['signed_volumes_m3'].values())) for k,v in output.items() if not v['pass']])
