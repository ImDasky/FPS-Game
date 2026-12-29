"""Actual exported vertex/face indices rendered top-down for native Near/Far LOD proof; not generated asset concept."""
import sys,json,hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
r=Path(sys.argv[1]);P=r/'production';O=r/'previews/registered-source';im=Image.new('RGB',(790,408),(22,26,28));d=ImageDraw.Draw(im);font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';f=ImageFont.truetype(font,15);small=ImageFont.truetype(font,12)
sources=[]
for i,tier in enumerate(['Near','Far']):
 file=P/f'SM_Halewick_SmoothAsphalt_0_1_{tier}.obj';v=[];F=[]
 for l in file.read_text().splitlines():
  if l.startswith('v '):v.append([float(x)for x in l.split()[1:]])
  elif l.startswith('f '):F.append([int(k.split('/')[0])-1 for k in l.split()[1:]])
 x0=14+i*394;y0=35;span=368
 def xy(idx):x,y,z=v[idx];return (x0+span*x/.625,y0+span*(z-.625)/.625)
 for tri in F:
  y=sum(v[k][1]for k in tri)/3;g=int(max(0,min(240,128+28000*y)));d.polygon([xy(k)for k in tri],fill=(g,min(255,g+1),min(255,g+5)))
 for tri in F:d.line([xy(k)for k in tri+[tri[0]]],width=1,fill=(49,58,60))
 d.text((x0,9),f'{tier}: {len(F):,} actual triangles • 0.625 m cell',font=f,fill='white')
 sources.append({'mesh':file.name,'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'actual_triangles':len(F)})
f=O/'08-actual-native-near-far-topology.jpg';im.save(f,quality=83,optimize=True)
(r/'evidence/actual-native-topology-view.json').write_text(json.dumps({'scope':'Actual exported native OBJ vertex and face indices, same source cell, top-down topology only. Not GPU output or concept.','actual_sources':sources,'actual_projection_image_sha256':hashlib.sha256(f.read_bytes()).hexdigest()},indent=2)+'\n')
