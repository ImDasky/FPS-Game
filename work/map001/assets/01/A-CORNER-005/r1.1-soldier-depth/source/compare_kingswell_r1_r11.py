"""Compare actual indexed written geometry AND UVs per brick component independent of global index renumbering."""
from pathlib import Path
import sys,json
import numpy as np
A,B=map(Path,sys.argv[1:]);j,k=[json.loads((x/'source-dimensions.json').read_text()) for x in (A,B)]
def read(p,role):
 v=[];u=[];f=[];ix=[]
 for l in (p/role['file']).read_text().splitlines():
  if l.startswith('v '):v.append(list(map(float,l.split()[1:])))
  elif l.startswith('vt '):u.append(list(map(float,l.split()[1:])))
  elif l.startswith('f '):
   a=np.array([list(map(int,x.split('/'))) for x in l.split()[1:]])-1;f.append(a[:,0]);ix.append(a[:,1])
 return np.array(v),np.array(u),np.array(f),np.array(ix)
out={}
for t in ['Near','Far']:
 r,s=[x['roles']['Brick'+t] for x in [j,k]];a,b=[read(p,q) for p,q in [(A,r),(B,s)]]
 pos=0;pos2=0;changed=[];same=[]
 for p,q in zip(r['parts'],s['parts']):
  assert p['name']==q['name'];f1=a[2][pos:pos+p['triangles']];i1=a[3][pos:pos+p['triangles']];f2=b[2][pos2:pos2+q['triangles']];i2=b[3][pos2:pos2+q['triangles']]
  if np.array_equal(a[0][f1],b[0][f2]) and np.array_equal(a[1][i1],b[1][i2]):same.append(p['name'])
  else:changed.append(p['name'])
  pos+=p['triangles'];pos2+=q['triangles']
 assert changed==['Front_33_5','Side_33_5'] and len(same)==155
 out[t]={"exact_unchanged_actual_triangle_position_and_UV_components":len(same),"changed_actual_components":changed}
print(json.dumps(dict(scope="Actual indexed triangle positions and exact UVs matched per named written original brick component; no asserted generator-only equality.",tiers=out),indent=2))
