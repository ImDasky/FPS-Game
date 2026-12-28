"""Recover which UV isle really belongs to the *outside* of the published brass vessel. No vendor mesh used as new geometry."""
import json,pathlib,hashlib,urllib.request as u, numpy as np
from PIL import Image,ImageDraw
root=pathlib.Path(__file__).resolve().parents[1];D=root/'provider'; data=json.loads((D/'inventory.json').read_text())['gltf']['1k']['gltf']
def download(e):
 b=u.urlopen(u.Request(e['url'],headers={'User-Agent':'Map001 environment registered material source'}),timeout=60).read();assert len(b)==e['size'] and hashlib.md5(b).hexdigest()==e['md5'];return b
g=json.loads(download(data)); binary=download(data['include']['brass_pot_02.bin']);print(g['nodes'],[m.get('name') for m in g['meshes']])
def arr(i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];T={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']];k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];return np.ndarray((a['count'],k),dtype=T,buffer=binary,offset=a.get('byteOffset',0)+v.get('byteOffset',0),strides=(v.get('byteStride',np.dtype(T).itemsize*k),np.dtype(T).itemsize)).copy()
masks={k:Image.new('L',(1024,1024),0) for k in ('outer','inner','top','bottom')};draw={k:ImageDraw.Draw(v) for k,v in masks.items()}
for mi,m in enumerate(g['meshes']):
 for prim in m['primitives']:
  a=prim['attributes'];pos=arr(a['POSITION']);uv=arr(a['TEXCOORD_0']);nor=arr(a['NORMAL']);tri=arr(prim['indices']).reshape(-1,3)
  # GLTF +Y is up. Trunk center from centered bottom; do not use side handles.
  print('xyz bounds',pos.min(axis=0),pos.max(axis=0));rad_center=(pos.min(axis=0)+pos.max(axis=0))/2
  for ids in tri:
   cen=pos[ids].mean(axis=0);n=nor[ids].mean(axis=0);rad=cen-rad_center;rad[1]=0;rd=np.linalg.norm(rad); hn=np.linalg.norm(n[[0,2]])
   if rd<1e-6:continue
   dot=n@rad/rd
   label='outer' if dot>.65 and abs(n[1])<.68 else 'inner' if dot<-.60 and abs(n[1])<.68 else 'bottom' if n[1]<-.82 else 'top' if n[1]>.82 else None
   if label:draw[label].polygon([tuple((v*1024).tolist())for v in uv[ids]],fill=255)
for k,m in masks.items():
 m.save(root/'evidence'/f'supplier-UV-{k}.png')
 # region extents
 print(k,np.count_nonzero(np.asarray(m)))
