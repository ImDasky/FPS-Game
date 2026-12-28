"""Original glTF interchange files generated from the exact native OBJ and PBR atlas.
No dependency on lossy intermediate exporters. GLTF UV V=1-OBJ V."""
from pathlib import Path
import json,struct,sys
import numpy as np
P=Path(__file__).resolve().parents[1];A=P/'production';OUT=P/'author/interchange';OUT.mkdir(exist_ok=True)
MESHES=P/'production/meshes';MAPS=Path(sys.argv[1]);
for tier in ['Near','Far']:
 v=[];u=[];n=[];f=[]
 for l in (MESHES/f'SM_Avenwood_{tier}.obj').read_text().splitlines():
  s=l.split()
  if not s:continue
  if s[0]=='v':v.append(tuple(map(float,s[1:])))
  if s[0]=='vt':u.append(tuple(map(float,s[1:])))
  if s[0]=='vn':n.append(tuple(map(float,s[1:])))
  if s[0]=='f':f.append([tuple(int(t)-1 for t in tok.split('/'))for tok in s[1:]])
 nv=[];nu=[];nn=[];ii=[];seen={}
 for face in f:
  for a,b,c in face:
   k=(a,u[b],c)
   if k not in seen:
    seen[k]=len(nv);nv.append(v[a]);nu.append((u[b][0],1-u[b][1]));nn.append(n[c])
   ii.append(seen[k])
 view=[];access=[];blob=bytearray()
 def buffer(data,target=None):
  i=len(view);start=len(blob);view.append({'buffer':0,'byteOffset':start,'byteLength':len(data)})
  if target:view[-1]['target']=target
  blob.extend(data);blob.extend(b'\x00'*((-len(blob))%4));return i
 def acc(data,ty,component,dtype,include=False,target=34962):
  ar=np.asarray(data,dtype=dtype);a={'bufferView':buffer(ar.tobytes(),target),'componentType':component,'count':len(ar),'type':ty}
  if include:a.update(min=ar.min(axis=0).tolist(),max=ar.max(axis=0).tolist())
  i=len(access);access.append(a);return i
 pos=acc(nv,'VEC3',5126,'<f4',True);uv=acc(nu,'VEC2',5126,'<f4');norm=acc(nn,'VEC3',5126,'<f4');ix=acc(ii,'SCALAR',5125,'<u4',False,34963)
 imgs=[]
 for ch in ['Color','Roughness','NormalGL']:imgs.append({'bufferView':buffer((MAPS/f'Avenwood_{ch}.png').read_bytes()),'mimeType':'image/png','name':ch})
 doc={'asset':{'version':'2.0','generator':'Avenwood R5 original inset fiber runouts; unchanged R4 optical responses'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':'F-WOOD-003_'+tier}],'meshes':[{'primitives':[{'attributes':{'POSITION':pos,'NORMAL':norm,'TEXCOORD_0':uv},'indices':ix,'material':0}]}],'materials':[{'name':'Avenwood PBR','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicRoughnessTexture':{'index':1},'metallicFactor':0,'roughnessFactor':1},'normalTexture':{'index':2,'scale':.78}}],'textures':[{'source':i}for i in range(3)],'images':imgs,'buffers':[{'byteLength':len(blob)}],'bufferViews':view,'accessors':access}
 b=json.dumps(doc,separators=(',',':')).encode();b+=b' '*((-len(b))%4);output=struct.pack('<4sII',b'glTF',2,28+len(b)+len(blob))+struct.pack('<I4s',len(b),b'JSON')+b+struct.pack('<I4s',len(blob),b'BIN\x00')+blob
 (OUT/f'SM_Avenwood_{tier}.glb').write_bytes(output)
