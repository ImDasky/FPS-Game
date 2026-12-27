"""Read both actual editable output meshes by component and hash attributed triangle corners; appended geometry cannot hide original vertices, normals or UV changes in unchanged groups."""
from pathlib import Path
import sys,hashlib,json
r=Path(sys.argv[1]);old=Path(sys.argv[2]);roles='wood edge top paint polymer zinc'.split()
def read(file):
 v=[];uv=[];n=[];com={};q=None
 for line in file.open():
  if line.startswith('v '):v.append(line[2:].strip())
  elif line.startswith('vn '):n.append(line[3:].strip())
  elif line.startswith('vt '):uv.append(line[3:].strip())
  elif line.startswith('# component '):
   if q:com[name]=[q.hexdigest(),count]
   name=line[12:].strip();q=hashlib.sha256();count=0
  elif line.startswith('f '):
   for a in line[2:].split():
    x,t,i=map(int,a.split('/'));q.update((v[x-1]+'|'+uv[t-1]+'|'+n[i-1]+';').encode())
   count+=1
 if q:com[name]=[q.hexdigest(),count]
 return com
by={}
for tier in ['Near','Far']:
 prev={};new={}
 for role in roles:
  rel=f'production/Map001/Props/C-TABLE-005/meshes/SM_Elsen_{role}_{tier}.obj'
  for dest,src in [(prev,old),(new,r)]:
   for k,val in read(src/rel).items():dest[role+'/'+k]=val
 assert len(prev)==26 and len(new)==50 and all(new[k]==v for k,v in prev.items())
 by[tier]={'all_original_component_geometry_normals_UVs_untouched':len(prev),'new_structural_parts':len(new)-len(prev),'unique_native_corners_triangle_witnesses_of_original_parts':sum(x[1]*3 for x in prev.values()),'existing':prev,'separately_added':{k:v for k,v in new.items()if k not in prev}}
(r/'proof/actual-original-mesh-parts-unchanged.json').write_text(json.dumps({'scope':'Reads emitted canonical position/UV/normal triangle corners for every prior named component; not line-number/filename comparison. No known stock furniture geometry changed.','tiers':by},indent=2)+'\n')
print([(k,v['all_original_component_geometry_normals_UVs_untouched'],v['new_structural_parts'])for k,v in by.items()])
