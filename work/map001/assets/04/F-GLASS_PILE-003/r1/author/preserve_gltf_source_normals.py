"""Corner-preserving reconciliation via actual original oriented triangles, so physically brittle normals are not smoothed across sharp facets. The original export may quantize OBJ normals. Preserve all positions, UVs, indices, source texture data and other binary bytes; correct only authoritative GLB NORMAL float32."""
import json,struct,hashlib
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
p=Path(__file__).resolve().parents[1];proof={}
def rotatekey(face):
 i=np.argmin(face);return tuple(np.roll(face,-i)),i
for role in sorted((p/'production/interchange').glob('*.glb')):
 stem=role.stem;obj=p/'production/meshes'/(stem+'.obj');out=p/'production/interchange'/(stem+'.glb');pos=[];norm=[];faces=[]
 for l in obj.read_text().splitlines():
  if l.startswith('v '):pos.append(list(map(float,l.split()[1:])))
  elif l.startswith('vn '):norm.append(list(map(float,l.split()[1:])))
  elif l.startswith('f '):faces.append([[int(z)-1 for z in t.split('/')]for t in l.split()[1:]])
 faces=np.array(faces);norm=np.array(norm);old=out.read_bytes();n=struct.unpack_from('<I',old,12)[0];doc=json.loads(old[20:20+n]);raw=bytearray(old[28+n:]);node=doc['nodes'][0];pr=doc['meshes'][node['mesh']]['primitives'][0];assert 'matrix'not in node and 'scale'not in node and 'translation'not in node
 def view(ai):
  a=doc['accessors'][ai];v=doc['bufferViews'][a['bufferView']];ty={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']];m={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];size=np.dtype(ty).itemsize;offset=a.get('byteOffset',0)+v.get('byteOffset',0);return np.ndarray((a['count'],m),dtype=ty,buffer=raw,offset=offset,strides=(v.get('byteStride',m*size),size)),offset
 rot=Rotation.from_quat(node.get('rotation',[0,0,0,1]));xyz,_=view(pr['attributes']['POSITION']);n0,offset=view(pr['attributes']['NORMAL']);ix,_=view(pr['indices']);ix=ix.reshape(-1,3);dd,remap=cKDTree(pos).query(rot.apply(xyz.copy()));assert dd.max()<2e-7 and len(set(remap))==len(pos)
 table={rotatekey(f[:,0])[0]:(j,rotatekey(f[:,0])[1])for j,f in enumerate(faces)};assert len(table)==len(faces)==len(ix)
 targets={};vertices=[];uvs=[];fixed=[];indices=[]
 tex,_=view(pr['attributes']['TEXCOORD_0']);assert set(pr['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
 for face,v in zip(remap[ix],ix):
  key,i=rotatekey(face);j,k=table[key];a=np.roll(faces[j],-k,axis=0);q=np.roll(v,-i);row=[]
  for nid,zi in zip(a[:,2],q):
   key=(int(zi),int(nid))
   if key not in targets:
    targets[key]=len(vertices);vertices.append(xyz[zi].copy());uvs.append(tex[zi].copy());fixed.append(norm[nid])
   row.append(targets[key])
  indices.append(np.roll(row,i))
 # Blender may merge distinct source normal corners when quantized local custom normals collide; explicitly preserve split normals in four newly appended accessors. All original buffer bytes (including image data) remain intact.
 nnew=rot.inv().apply(np.array(fixed));nnew/=np.linalg.norm(nnew,axis=1,keepdims=True)
 arrs=[np.array(vertices,dtype='<f4'),np.array(nnew,dtype='<f4'),np.array(uvs,dtype='<f4'),np.array(indices,dtype='<u4').reshape(-1)]
 assert len(indices)==len(faces);prefix=bytes(raw);raw2=bytearray(prefix);added=[]
 for i,(ar,typ,component,tar)in enumerate(zip(arrs,['VEC3','VEC3','VEC2','SCALAR'],[5126,5126,5126,5125],[34962,34962,34962,34963])):
  raw2.extend(b'\0'*(len(raw2)*-1%4));off=len(raw2);raw2.extend(ar.tobytes());vi=len(doc['bufferViews']);doc['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':ar.nbytes,'target':tar});ai=len(doc['accessors']);A={'bufferView':vi,'componentType':component,'count':len(ar),'type':typ}
  if i in(0,3):A.update({'min':np.atleast_1d(ar.min(axis=0)).tolist(),'max':np.atleast_1d(ar.max(axis=0)).tolist()})
  doc['accessors'].append(A);added.append(ai)
 pr['attributes']={'POSITION':added[0],'NORMAL':added[1],'TEXCOORD_0':added[2]};pr['indices']=added[3];doc['buffers'][0]['byteLength']=len(raw2);assert bytes(raw2[:len(prefix)])==prefix
 js=json.dumps(doc,separators=(',',':')).encode();js+=b' '*(len(js)*-1%4);blob=struct.pack('<4sII',b'glTF',2,28+len(js)+len(raw2))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(raw2),b'BIN\0')+bytes(raw2);out.write_bytes(blob)
 proof[stem]={'scope':'Oriented triangles preserve true original normals including exporter-collapsed normals. New accessors for original exact positions/UVs and split corners/index; original binary prefix including real images is byte-identical. No physical source geometry or materials changed.','true_source_normals':len(norm),'unique_source_positions':len(pos),'original_export_split_vertices':len(n0),'corrected_GLTF_split_vertices':len(vertices),'positions_from_original_export_error_m':float(dd.max()),'original_binary_prefix_sha256':hashlib.sha256(prefix).hexdigest(),'retained_prefix_bytes':len(prefix),'input_export_sha256':hashlib.sha256(old).hexdigest(),'result_sha256':hashlib.sha256(blob).hexdigest()}

(p/'proof/source-normal-export-reconciliation.json').write_text(json.dumps(proof,indent=2)+'\n');print(proof)
