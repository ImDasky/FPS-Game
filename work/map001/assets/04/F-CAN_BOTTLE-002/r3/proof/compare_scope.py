"""Exact bounded-revision proof for R3; compares serialized triangle triples (position/UV/normal),
not vertex IDs or source assertions. Legacy R2 directory may be supplied as command argument."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from PIL import Image
B=Path(__file__).resolve().parents[1];A=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else B.parent/'F-CAN_BOTTLE-002'
def geom(p):
 V=[];UV=[];N=[];G={};g=''
 for row in p.read_text().splitlines():
  x=row.split()
  if row.startswith('# component'):g=x[-1]
  elif x and x[0] in ('v','vt','vn'):{'v':V,'vt':UV,'vn':N}[x[0]].append(tuple(map(float,x[1:])))
  elif x and x[0]=='f':
   item=[tuple(int(j)-1 for j in v.split('/')) for v in x[1:]];G.setdefault(g,[]).append(tuple((V[i],UV[j],N[k]) for i,j,k in item))
 return G
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
R={'asset':'F-CAN_BOTTLE-002 R3','scope':'measured local shoulder only, exact original label/cap and heel-body tests','triangles':{},'textures':{}}
for lod in ('Near','Far'):
 ap=next((A/'production/meshes').glob('*'+lod+'.obj'));bp=next((B/'production/meshes').glob('*'+lod+'.obj'));a=geom(ap);b=geom(bp)
 e={'r2_sha256':h(ap),'r3_sha256':h(bp)};R['triangles'][lod]=e
 for k in ['cap','label','labelrim','body']:
  aa=[f for f in a[k] if k!='body' or max(v[0][0] for v in f)<=.024];bb=[f for f in b[k] if k!='body' or max(v[0][0] for v in f)<=.024]
  pos=lambda fs:np.array([[v[0] for v in face] for face in fs])
  uv=lambda fs:np.array([[v[1] for v in face] for face in fs])
  normal=lambda fs:np.array([[v[2] for v in face] for face in fs])
  e[k]={'triangles':len(aa),'position_exact':np.array_equal(pos(aa),pos(bb)),'UV_exact':np.array_equal(uv(aa),uv(bb)),'normal_exact':np.array_equal(normal(aa),normal(bb)),'normals_delta_abs_max':float(np.max(abs(normal(aa)-normal(bb))))}
  assert all(e[k][key] for key in ('position_exact','UV_exact','normal_exact')),e[k]
for a in sorted((A/'production/textures').glob('*.png')):
 b=B/'production/textures'/a.name;sa=np.array(Image.open(a)).astype(int);sb=np.array(Image.open(b)).astype(int);diff=np.any(sa!=sb,axis=2) if sa.ndim==3 else sa!=sb
 row={'R2':h(a),'R3':h(b),'exact_bytes':h(a)==h(b),'differing_pixels':int(diff.sum())}
 if diff.any():
  yy,xx=np.nonzero(diff);row['xy_box']=[int(xx.min()),int(yy.min()),int(xx.max()),int(yy.max())];row['all_print_cap_heel_material_texels_exact']=not diff[:300,:].any() and not diff[:,:350].any();row['roughness_delta_before_sRGB_ignored_range']=list(map(int,[np.min(sb-sa),np.max(sb-sa)]));assert 'Roughness' in a.name and row['all_print_cap_heel_material_texels_exact']
 R['textures'][a.name]=row
out=B/'proof/revision-locality.json';out.write_text(json.dumps(R,indent=2)+'\n');print(h(out),R['triangles'],R['textures'])
