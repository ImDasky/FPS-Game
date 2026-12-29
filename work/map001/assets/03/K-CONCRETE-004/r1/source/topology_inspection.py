"""Actual native OBJ topology projection, not renderer frame. Matched .25m square in Near and Far authored files."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import numpy as np,json,hashlib
r=Path(__file__).resolve().parents[1];P=r/'production'
size=420;image=Image.new('RGB',(2*size+16, size+48),(16,19,22));d=ImageDraw.Draw(image)
x0,z0=.375,.375;span=.25
for i,tier in enumerate(['Near','Far']):
 f=P/f'SM_Greystone_Aggregate_0_0_{tier}.obj';v=[];faces=[]
 for line in f.read_text().splitlines():
  if line.startswith('v '):v.append(list(map(float,line.split()[1:])))
  elif line.startswith('f '):faces.append([int(s.split('/')[0])-1 for s in line.split()[1:]])
 v=np.array(v);faces=np.array(faces);sel=faces[(v[faces][:,:,0].max(1)>=x0)&(v[faces][:,:,0].min(1)<=x0+span)&(v[faces][:,:,2].max(1)>=z0)&(v[faces][:,:,2].min(1)<=z0+span)]
 sub=Image.new('RGB',(size,size),(35,36,38));p=ImageDraw.Draw(sub)
 for face in sel:
  q=v[face];c=int(np.clip((q[:,1].mean()+.006)/.012*190+40,35,230));uv=[((x-x0)/span*(size-1),(z-z0)/span*(size-1))for x,y,z in q];p.polygon(uv,fill=(c,c,c));p.line(uv+[uv[0]],fill=(60,135,165),width=1)
 image.paste(sub,(i*(size+16),26));d.text((i*(size+16)+4,7),tier+' actual mesh / 250mm square',(230,234,239));d.text((i*(size+16)+11,size+31),f'{len(sel)} actual intersecting triangles',(220,220,220));d.line((i*(size+16)+size-95,size+36,i*(size+16)+size-11,size+36),fill=(240,240,240),width=2);d.text((i*(size+16)+size-98,size+21),'50mm',(240,240,240))
out=r/'previews'/'registered-right-handed'/'07-actual-native-topology.jpg';image.save(out,quality=92)
