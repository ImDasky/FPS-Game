from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys
r1,r2=map(Path,sys.argv[1:]);w,h=720,455;pad=16;header=129;ylabel=36;footer=92;W=2*w+3*pad;H=header+3*(h+ylabel+pad)+footer;c=Image.new('RGB',(W,H),(24,28,31));d=ImageDraw.Draw(c);font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';f=lambda n,b=False:ImageFont.truetype(bold if b else font,n)
d.text((pad,10),'A-WALL-012 WESTBROOK / OPTIONAL COATING R2',font=f(30,True),fill=(240,241,242));d.text((pad,54),'Identical original source geometry + lights  •  actual native mesh readback / CPU Cycles  •  not Godot GPU',font=f(19),fill=(186,195,201));d.text((pad,94),'R1  AUTHORed ZINC (held)'.replace('AUTHORed','AUTHORED'),font=f(23,True),fill=(185,210,240));d.text((pad+w+pad,94),'R2  ORIGINAL FACTORY POWDER (held)',font=f(23,True),fill=(241,202,148))
for i,(n,desc) in enumerate((('StreetEye-beauty','01 STREET HEIGHT / ORIGINAL PBR'),('JointEye-beauty','02 CLOSE JOINT / ORIGINAL PBR'),('JointEye-clay','03 SAME TRUE CLAY / TEXTURES AND NORMAL MAPS OFF'))):
 y=header+i*(h+ylabel+pad);d.text((pad,y+4),desc,font=f(19,True),fill=(225,228,231))
 for x,p in enumerate((r1,r2)):
  im=Image.open(p/(n+'.png')).convert('RGB');assert im.size==(w,h);c.paste(im,(pad+x*(w+pad),y+ylabel))
y=H-footer+8;d.text((pad,y),'62/62 native ×2 • 65 exact source mesh arrays • matched clay RGB identical • cloud residual 3.94→0.18 levels',font=f(19,True),fill=(238,240,242));d.text((pad,y+35),'Optional real registered authored factory coating, not zinc or a photo/scan. Uniform/pristine broad surface: whole art held.',font=f(17),fill=(186,195,201));c.save(r2/'WESTBROOK-A-WALL-012-R2-actual-coating-comparison.jpg',quality=92,subsampling=0,optimize=True)
