"""Independent audit on written actual profile-loop vertices for all swept sash/gasket rings."""
from pathlib import Path
import numpy as np,json,sys,hashlib
p=Path(sys.argv[1]);ex=json.loads((p/'native/source-dimensions.json').read_text());a=[]
def cross(u,v):return u[...,0]*v[...,1]-u[...,1]*v[...,0]
for key in ['Outer','OuterSeal','Leaf','GlassSeal']:
 role=ex['roles'][key];f=p/'native'/role['file'];assert hashlib.sha256(f.read_bytes()).hexdigest()==role['sha256'];v=np.array([list(map(float,s.split()[1:]))for s in f.read_text().splitlines()if s.startswith('v ')]);off=0
 for comp in role['parts']:
  rings=v[off:off+comp['vertices']].reshape(-1,8,3);off+=comp['vertices'];count=0;tests=0
  # Four actual formed corners and four adjacent cross-section stations, not merely ideal input profile.
  for i in range(8):
   q=rings[:,i,:][:,[1,2]] if i in [0,1,4,5] else rings[:,i,:][:,[0,2]]
   d=np.roll(q,-1,axis=0)-q;ii,jj=np.triu_indices(len(q),1);ok=(jj!=ii+1)&~((ii==0)&(jj==len(q)-1));ii=ii[ok];jj=jj[ok]
   x=cross(d[ii],q[jj]-q[ii]);y=cross(d[ii],q[jj]+d[jj]-q[ii]);z=cross(d[jj],q[ii]-q[jj]);w=cross(d[jj],q[ii]+d[ii]-q[jj]);count+=int(np.sum((x*y<-1e-20)&(z*w<-1e-20)));tests+=len(ii)
  a.append(dict(role=key,part=comp['name'],proper_crossings=count,nonadjacent_section_segment_pairs=tests))
report={'scope':'Actual written original swept profile sections, all eight actual perimeter sample vertices per closed ring. Proper crossings only; independent source manifold/topology and Godot seat validation separate.','roles':a}
(p/'checks/actual-profile-crossing-audit.json').write_text(json.dumps(report,indent=2)+'\n');print(report);assert all(v['proper_crossings']==0 for v in a)
