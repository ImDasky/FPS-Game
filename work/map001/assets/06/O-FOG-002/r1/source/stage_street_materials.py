"""Native street GLBs intentionally ship with no material descriptors. Recover true primitive membership and six sibling .tres overrides for Blender's diagnostic stage, instead of pretending its plain gray imported mesh is a finished native surface. Never changes supplied files."""
import bpy,json,numpy as np,struct,re,hashlib
from pathlib import Path
def attach(key,p,objects,base):
 donors={'road':('MAT_URB_Asphalt033.tres','MAT_URB_AsphaltDetail.tres'),'curb':('MAT_URB_Curb_Limestone.tres','MAT_URB_Curb_Joint.tres'),'walk':('MAT_URB_Sidewalk_ConcreteShared.tres','MAT_URB_Sidewalk_Joint.tres')}
 if key not in donors:return None
 rp=Path(base);p=Path(p);asset=p.read_bytes();nn=struct.unpack_from('<I',asset,12)[0];j=json.loads(asset[20:20+nn]);blob=memoryview(asset)[28+nn:];acc=j['accessors']
 assert len(j['meshes'])==1 and len(objects)==1
 def get(i):
  a=acc[i];v=j['bufferViews'][a['bufferView']];start=v.get('byteOffset',0)+a.get('byteOffset',0);tp={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']];nd={'SCALAR':1,'VEC3':3}[a['type']];d=np.dtype(tp);stride=v.get('byteStride',nd*d.itemsize);return np.ndarray((a['count'],nd),dtype=tp,buffer=blob,offset=start,strides=(stride,d.itemsize))
 # Map sorted independent geometric triangle triples at six decimals, never infer membership by roughness, centroid distance or material name.
 def ids(pts):return tuple(sorted(tuple(round(float(x),6) for x in v)for v in pts))
 lookup={};counts=[];roles=[]
 for pr_no,pr in enumerate(j['meshes'][0]['primitives']):
  P=get(pr['attributes']['POSITION']);I=get(pr['indices']).reshape(-1,3);counts.append(len(I))
  for t in I:
   k=ids(P[t]);assert k not in lookup or lookup[k]==pr_no;lookup[k]=pr_no
 obj=objects[0];mesh=obj.data;local=np.array([list(v.co)for v in mesh.vertices]);polygons=[np.array(v.vertices)for v in mesh.polygons]
 conversions=[local,local[:,[0,2,1]]*[1,1,-1],local[:,[0,2,1]]*[1,-1,1]]
 for conv in conversions:
  role=[lookup.get(ids(conv[f]))for f in polygons]
  if all(v is not None for v in role):break
 assert all(v is not None for v in role),(key,'primitive source mismatch',sum(x is None for x in role),len(role))
 assert [role.count(0),role.count(1)]==counts
 matpins=[]
 for descr in donors[key]:
  T=(rp/descr).read_text();m=bpy.data.materials.new('Native receiver role '+descr);m.use_nodes=True;n=m.node_tree.nodes;L=m.node_tree.links;bs=n.get('Principled BSDF');maps={mid:name for name,mid in re.findall(r'path="res://textures/([^"]+)" id="([^"]+)"',T)}
  tx={};texpin={};world='uv1_world_triplanar = true' in T;geo=n.new('ShaderNodeNewGeometry');uv=n.new('ShaderNodeTexCoord');factor=float(re.search(r'uv1_scale = Vector3\(([\d.]+)',T).group(1))
  vec=n.new('ShaderNodeVectorMath');vec.operation='SCALE';vec.inputs['Scale'].default_value=factor;L.new(geo.outputs['Position']if world else uv.outputs['UV'],vec.inputs[0])
  for mid,path in maps.items():
   f=rp/'textures'/path;im=bpy.data.images.load(str(f),check_existing=True);im.colorspace_settings.name='sRGB' if mid=='1'else'Non-Color';tt=n.new('ShaderNodeTexImage');tt.image=im;tt.extension='REPEAT' if 'texture_repeat = true' in T else 'EXTEND'
   if world:tt.projection='BOX';tt.projection_blend=.22
   L.new(vec.outputs[0],tt.inputs['Vector']);tx[mid]=tt;texpin[path]=hashlib.sha256(f.read_bytes()).hexdigest()
  bs.inputs['Metallic'].default_value=0.;bs.inputs['IOR'].default_value=1.50
  normal=n.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=float(re.search(r'normal_scale = ([\d.]+)',T).group(1));L.new(tx['2'].outputs['Color'],normal.inputs['Color']);L.new(normal.outputs['Normal'],bs.inputs['Normal']);L.new(tx['3'].outputs['Color'],bs.inputs['Roughness'])
  prod=n.new('ShaderNodeMixRGB');prod.blend_type='MULTIPLY';prod.inputs[0].default_value=1.;L.new(tx['1'].outputs['Color'],prod.inputs[1]);term=re.search(r'albedo_color = Color\((.*?)\)',T)
  tint=[float(x)for x in term.group(1).split(',')[:3]] if term else [1,1,1];prod.inputs[2].default_value=tuple((a/12.92 if a<=.04045 else ((a+.055)/1.055)**2.4)for a in tint)+(1.,)
  # Native ambient-only AO isn't a new shadow painted on every direct light. Modulate only diffuse secondary light in this source witness.
  amb=n.new('ShaderNodeMixRGB');amb.blend_type='MULTIPLY';lp=n.new('ShaderNodeLightPath');L.new(lp.outputs['Is Diffuse Ray'],amb.inputs[0]);L.new(prod.outputs[0],amb.inputs[1]);L.new(tx['4'].outputs['Color'],amb.inputs[2]);L.new(amb.outputs[0],bs.inputs['Base Color'])
  roles.append(m);matpins.append({'native_material':descr,'native_material_sha256':hashlib.sha256((rp/descr).read_bytes()).hexdigest(),'projection':'source world-metric box, Blender approximation'if world else 'source UV1','texture_files':texpin})
 mesh.materials.clear()
 for m in roles:mesh.materials.append(m)
 for f,idx in zip(mesh.polygons,role):f.material_index=idx
 return {'verified_original_primitive_triangles':counts,'rebound_blender_face_counts':[sum(f.material_index==i for f in mesh.polygons) for i in [0,1]],'tres_and_textures':matpins}
