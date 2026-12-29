"""Actual native geometry/source texture closeups with matched camera. CPU source inspection only."""
from pathlib import Path
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parents[1];P=R.parent/'r1'
# Import only source functions and actual native capture setup, never replay script's production loop.
def load_prefix(p):
 source=p.read_text();prefix=source.split("for n in ['street','side']:",1)[0]
 ns={'__file__':str(p),'__name__':'actual_source_detail'}
 exec(compile(prefix,str(p),'exec'),ns,ns)
 return ns
old=load_prefix(P/'source/render_actual_native_art.py');new=load_prefix(R/'source/render_actual_native_art_r2.py')
cam={'eye':[.43,-.55,1.95],'target':[0,0,.02],'lens':39.}
W,H=365,267;clear=np.tile(np.array([.075,.080,.086],np.float32),(H,W,1))
for role in [0,1]:
 frame={'phase':.5,'native_mesh_instances':[{'shape':role,'world':[[1.,0.,0.],[0.,1.,0.],[0.,0.,1.],[0.,0.,0.]],'instance_tint':[1.,1.,1.],'opacity':1.}]}
 for lab,S in [('r1',old),('r2',new)]:
  J,_=S['render'](clear,cam,frame,3,wrong=True);S['wr'](R/'previews'/f'native-detail-{role}-{lab}.png',J)
 # Actual R2 geometry neutral/clay albedo, UV still uses actual geometry, no replacement mesh.
 maps=new['maps'];saved=maps[role]
 maps[role]=[[np.full_like(x,.37)for x in saved[0]],[np.full_like(x,.91)for x in saved[1]]]
 old_shape=new['shape'][role];new['shape'][role]=(old_shape[0],old_shape[1],np.ones_like(old_shape[2]),old_shape[3])
 J,_=new['render'](clear,cam,frame,3,wrong=True);new['wr'](R/'previews'/f'native-detail-{role}-r2-clay.png',J)
 maps[role]=saved;new['shape'][role]=old_shape
f='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';font=ImageFont.truetype(f,17);small=ImageFont.truetype(f,13);headline=ImageFont.truetype(f,21)
card=Image.new('RGB',(3*W+30,2*H+132),(22,26,30));D=ImageDraw.Draw(card)
D.text((10,7),'Harrowby · actual native geometry and source-material R1 → R2b closeup',font=headline,fill='white')
D.text((10,36),'Matched camera, mesh role and scale. CPU ray intersection of captured native vertices/normal/UV/source maps. Not native GPU.',font=small,fill=(208,215,219))
for role in [0,1]:
 for j,k in enumerate(['r1','r2','r2-clay']):
  A=Image.open(R/'previews'/f'native-detail-{role}-{k}.png').convert('RGB');x=8+j*(W+7);y=58+role*(H+30);card.paste(A,(x,y));D.text((x,y+H+2),('Folded paper'if role==0 else 'Dry leaf')+' · '+['R1 native color','R2b source map','R2b neutral clay'][j],font=font,fill='white')
card.save(R/'previews/Harrowby-R2b-actual-native-detail.jpg',quality=90,subsampling=1)
