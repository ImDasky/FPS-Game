"""Bake caliper from the immutable Near pairs in the saved native OBJ, directly into five small independent linear maps. Measured shell maps affect the Near shader only. Far keeps the shared two original textures, no screen copy. No independent asset count for technical maps."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
import json,re
from form import parts
P=Path(__file__).resolve().parents[1];D=P/'production';M=D/'materials';S=192;rows=[]
for part in parts:
 n,k=part['n'],part['finish'];nu,nv=part['grid'];p=D/f'meshes/Near_{n}.obj';v=np.asarray([list(map(float,line.split()[1:]))for line in p.read_text().splitlines() if line.startswith('v ')])
 paired=v[:(nu+1)*(nv+1)*2].reshape(nv+1,nu+1,2,3);th=np.linalg.norm(paired[:,:,0]-paired[:,:,1],axis=2);assert th.min()>.00065 and th.max()<.00795
 py,px=np.mgrid[0:S,0:S];U=(px+.5)/S;V=1-(py+.5)/S;ifu=np.clip((U-.025)/.948,0,1);ifv=np.clip((V-.055)/.675,0,1);b=map_coordinates(th,[ifv*nv,ifu*nu],order=1,mode='nearest',prefilter=False)
 loop=[(i,0)for i in range(nu)]+[(nu,j)for j in range(nv)]+[(i,nv)for i in range(nu,0,-1)]+[(0,j)for j in range(nv,0,-1)];rings=np.array([th[j,i]for i,j in loop]+[th[0,0]])
 edge=np.interp(ifu*len(loop),np.arange(len(loop)+1),rings);b=np.where(V>.765,edge,b);q=np.uint8(np.rint(np.clip(b/.008,0,1)*255));(D/'maps').mkdir(exist_ok=True);path=D/f'maps/{n}_WallCaliper.png';Image.fromarray(q,'L').save(path,optimize=True)
 src=(M/(k+'_Close.tres')).read_text().replace('load_steps=4','load_steps=5').replace('[resource]','[ext_resource type="Texture2D" path="../maps/'+path.name+'" id="h"]\n\n[resource]');src+='shader_parameter/mesh_caliper = ExtResource("h")\n';src=src.replace('resource_name = "Comber_'+k,'resource_name = "Comber_'+n);(M/(n+'_Optic.tres')).write_text(src)
 rows.append({'part':n,'family':k,'true_mesh_minmax_mm':[float(th.min()*1000),float(th.max()*1000)],'baked_minmax_mm':[float(q.min()*.008*1000/255),float(q.max()*.008*1000/255)],'source_obj':str(p.relative_to(P)),'resolution':[S,S],'encode_metres_per_unit':.008,'maximum_quantization_mm':.5*.008/255*1000})
shader=M/'Comber_CloseOptical.gdshader';text=shader.read_text().replace('uniform vec3 absorption_per_m;','uniform vec3 absorption_per_m;\nuniform sampler2D mesh_caliper : hint_default_white, repeat_disable, filter_linear_mipmap_anisotropic;').replace('float travel=0.001*shell_mm*','float measured_caliper=max(0.00065,texture(mesh_caliper,UV).r*0.008);\n float travel=measured_caliper*');shader.write_text(text)
q=D/'F-GLASS_PILE-002.tscn';s=q.read_text();s=re.sub(r'^\[ext_resource type="Material" path="materials/\w+_Close\.tres" id="m\w+_Close"\]\n','',s,flags=re.M).replace('load_steps=19','load_steps=20')
for row in rows:
 n,k=row['part'],row['family'];marker='[node name="Comber_TumbledBottleGlass"';s=s.replace(marker,f'[ext_resource type="Material" path="materials/{n}_Optic.tres" id="{n}_Optic"]\n\n'+marker,1)
 for block in s.split('[node')[1:]:
  if block.startswith(f' name="Near_{n}"'):
   s=s.replace(block,block.replace(f'material_override = ExtResource("m{k}_Close")',f'material_override = ExtResource("{n}_Optic")'))
q.write_text(s)
(P/'proof/caliper-from-real-mesh.json').write_text(json.dumps(rows,indent=2)+'\n');print([(r['part'],np.round(r['true_mesh_minmax_mm'],3).tolist())for r in rows])

# The generic near-family outputs are working authoring templates, not additional runtime materials.
templates=P/'author/family-templates';templates.mkdir(exist_ok=True)
for k in ['Amber','Seafoam','Olive','Flint']:
 p=M/(k+'_Close.tres')
 if p.is_file():p.replace(templates/p.name)
