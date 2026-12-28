"""Orthographic wire inspection generated from actual source OBJ faces. Not a native engine screenshot."""
from pathlib import Path
import math,numpy as np
from PIL import Image,ImageDraw,ImageFont
import argparse
p=argparse.ArgumentParser();p.add_argument('--production',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
def font(sz,b=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else'')+'.ttf',sz)
def read(path):
 v=[];f=[]
 for l in path.read_text().splitlines():
  q=l.split()
  if not q:continue
  if q[0]=='v':v.append([float(x)for x in q[1:]])
  elif q[0]=='f':f.append([int(x.split('/')[0])-1 for x in q[1:4]])
 return np.asarray(v),np.asarray(f)
out=Image.new('RGB',(1150,814),'#182126');d=ImageDraw.Draw(out);d.text((26,20),'LARKSPUR COURT  /  EDITABLE SURFACE TOPOLOGY',font=font(25,True),fill='#edf3eb');d.text((26,59),'True top projection from the source meshes. Both lids are 655 × 747 mm.',font=font(15),fill='#c7d3ce')
for col,tier in enumerate(['Near','Far']):
 px0=40+col*564;py0=140;sc=695;d.text((px0,100),tier.upper()+'  /  exposed-aggregate field + socket liners',font=font(17,True),fill='#d7e3d9')
 for role,rgb in [('RemovableAggregate','#69938e'),('LidSockets','#edbc78')]:
  vv,ff=read(a.production/(role+'-'+tier+'.obj'));T=vv[ff];normal=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);sel=normal[:,1]>0; ed=set()
  for tri in ff[sel]:
   for i,j in [(0,1),(1,2),(2,0)]:
    v0=vv[tri[i]];v1=vv[tri[j]]
    if min(v0[1],v1[1])<.082:continue
    pt=lambda v:(round(px0+(v[0]-.785)*sc,1),round(py0+(-v[2]-2.56)*sc,1))
    ab=tuple(sorted((pt(v0),pt(v1))))
    if ab not in ed:d.line(ab,fill=rgb,width=1);ed.add(ab)
 d.line((px0+6,722,px0+6+.2*sc,722),fill='#eef2e8',width=4);d.line((px0+6,716,px0+6,728),fill='#eef2e8',width=2);d.line((px0+6+.2*sc,716,px0+6+.2*sc,728),fill='#eef2e8',width=2);d.text((px0+6,735),'200 mm  ·  physical mesh scale',font=font(15),fill='#e7eee7')
d.text((26,783),'Teal = real cast surface mesh. Gold = separate, physically recessed sleeve fixtures. Not UV texture lines.',font=font(15),fill='#acbebc');out.save(a.out,optimize=True)
