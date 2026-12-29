"""Preserve the authoritative game OBJ normals in the interoperable glTF/GLB. Blender's imported OBJ custom-normal encoding produced a slightly different direction on a handful of R1 normals. Keep Blender's complete original GLB structure, material/embedded textures, positions, tangents when present, UVs and indices; adjust only float32 NORMAL to the source in glTF node-local axes. Unchanged attributes are explicitly checked. Safe to rerun on generated candidate GLBs before a final register is frozen."""
import json,struct,sys,hashlib
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
p=Path(__file__).resolve().parents[1];proof={}
for role in ['Near','Far']:
 stem='SM_URB_Wyndley_'+role;obj=p/'production/meshes'/(stem+'.obj');out=p/'production/interchange'/(stem+'.glb');pos=[];source=[]
 for line in obj.read_text().splitlines():
  if line.startswith('v '):pos.append(list(map(float,line.split()[1:])))
  elif line.startswith('vn '):source.append(list(map(float,line.split()[1:])))
 old=out.read_bytes();n=struct.unpack_from('<I',old,12)[0];doc=json.loads(old[20:20+n]);raw=bytearray(old[28+n:]);node=doc['nodes'][0];pr=doc['meshes'][node['mesh']]['primitives'][0];assert 'matrix'not in node and 'scale'not in node and 'translation'not in node
 def view(ai):
  a=doc['accessors'][ai];v=doc['bufferViews'][a['bufferView']];assert a['componentType']==5126 and a['type']=='VEC3';return np.ndarray((a['count'],3),dtype='<f4',buffer=raw,offset=a.get('byteOffset',0)+v.get('byteOffset',0),strides=(v.get('byteStride',12),4)),v.get('byteOffset',0)+a.get('byteOffset',0)
 mat=Rotation.from_quat(node.get('rotation',[0,0,0,1]));v,_=view(pr['attributes']['POSITION']);a,offset=view(pr['attributes']['NORMAL']);dd,ix=cKDTree(pos).query(mat.apply(v.copy()));assert dd.max()<2e-7 and len(set(ix))==len(pos)and len(source)==len(pos)
 fixed=mat.inv().apply(np.array(source)[ix]);fixed/=np.linalg.norm(fixed,axis=1,keepdims=True);before=a.copy()
 # Only compare orientations after unit normalization; avoid conflating a tiny float32 norm-length discrepancy with an angle change.
 angles=np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i',fixed,before)/np.linalg.norm(before,axis=1),-1,1)))
 a[:]=fixed.astype('<f4');before_bytes=old[28+n:];actual=np.flatnonzero(np.frombuffer(bytes(raw),dtype=np.uint8)!=np.frombuffer(before_bytes,dtype=np.uint8));allowed=set(offset+i*a.strides[0]+j for i in range(a.shape[0])for j in range(12));assert all(int(i)in allowed for i in actual)
 # Normal accessors normally have no min/max, but preserve legal metadata even when exporter included bounds.
 accessor=doc['accessors'][pr['attributes']['NORMAL']]
 if 'min'in accessor:accessor['min']=a.min(0).astype(float).tolist()
 if 'max'in accessor:accessor['max']=a.max(0).astype(float).tolist()
 js=json.dumps(doc,separators=(',',':')).encode();js+=b' '*(len(js)*-1%4);blob=struct.pack('<4sII',b'glTF',2,28+len(js)+len(raw))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(raw),b'BIN\0')+bytes(raw);out.write_bytes(blob)
 proof[role]={'scope':'Components written only to original float32 NORMAL accessors in their actual node-local space. Exact indexed vertex positions, polygon winding, UVs, embedded images, material graph and geometry remained byte-identical in binary buffer.','input_export_sha256':hashlib.sha256(old).hexdigest(),'result_sha256':hashlib.sha256(blob).hexdigest(),'declared_source_vertices':len(source),'GLB_split_vertices':len(a),'original_max_normal_delta_degrees':float(angles.max()),'changed_binary_bytes':len(actual),'max_source_position_error_m':float(dd.max())}
(p/'proof/source-normal-export-reconciliation.json').write_text(json.dumps(proof,indent=2)+'\n');print(proof)
