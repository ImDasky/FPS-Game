"""Actual captured native facets, not a conceptual illustration or native GPU."""
from pathlib import Path
import json,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).resolve().parents[1]
a=json.loads((r/'tests/native-motion-primary.json').read_text())['actual_native_mesh_roles']
frame=Image.new('RGB',(1100,640),(33,37,40));d=ImageDraw.Draw(frame);f='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';title=ImageFont.truetype(f,22);med=ImageFont.truetype(f,15)
d.text((16,9),'Harrowby R1 — actual native closed folded geometry inspection',font=title,fill='white')
d.text((16,40),'CPU orthographic projection from actual Godot captured triangles, vertex colors and normals. Enlarged mesh detail; not GPU.',font=med,fill=(208,215,220))
def unit(v):return v/np.linalg.norm(v)
def srgb(x):
 x=np.clip(x,0,1);return np.where(x<.0031308,12.92*x,1.055*x**(1/2.4)-.055)
eye=unit(np.array([.43,-.55,1.]));u=unit(np.cross([0,1,0],eye));v=unit(np.cross(eye,u));light=unit(np.array([-.30,.84,.46]))
for k,g in enumerate(a):
 V=np.asarray(g['vertices']).reshape(-1,3,3);N=np.asarray(g['normals']).reshape(-1,3,3);C=np.asarray(g['vertex_rgba']).reshape(-1,3,4)[:,:,:3]
 depth=(V.mean(1)@eye);xy=np.stack([V@u,-V@v],2);center=(xy.max((0,1))+xy.min((0,1)))/2;xy=(xy-center)*187.
 for j,mode in enumerate(['native color','solid neutral / wire']):
  for i in np.argsort(depth):
   # Actual outward face normals and geometry; hidden backfaces omitted.
   if N[i].mean(0)@eye<=0:continue
   p=xy[i]+[280+j*535,196+k*267]
   shade=.79+.21*max(0.,float(N[i].mean(0)@light))
   rgb=srgb(C[i].mean(0)*shade) if j==0 else srgb(np.repeat(.36*shade,3))
   d.polygon([tuple(x)for x in p],fill=tuple(map(int,np.clip(rgb*255,0,255))),outline=None if j==0 else (43,49,54))
  label=f'{"Folded sheet" if k==0 else "Dry leaf"} — {mode} · {len(V)} native triangles'
  d.text((27+j*535,298+k*267),label,font=med,fill='white')
frame.save(r/'previews'/'Harrowby-actual-native-fold-inspection.jpg',quality=90,subsampling=1)
