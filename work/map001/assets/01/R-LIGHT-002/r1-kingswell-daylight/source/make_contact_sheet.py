from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys
p=Path(sys.argv[1]);w,h=720,455;pad=18;top=132;rowlabel=40;footer=83; width=2*w+3*pad;height=top+4*(h+rowlabel+pad)+footer; canvas=Image.new('RGB',(width,height),(27,30,34));d=ImageDraw.Draw(canvas); font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; sem='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
f=lambda size,b=False:ImageFont.truetype(sem if b else font,size)
d.text((pad,14),'R-LIGHT-002  |  KINGSwELL DAYLIGHT / REAL RELIEF'.replace('KINGSwELL','KINGSWELL'),font=f(30,True),fill=(240,243,245));d.text((pad,57),'Actual original native-source geometry  •  Fixed first-person cameras  •  CPU Cycles (not Godot GPU)',font=f(18),fill=(176,188,198))
for i,(tag,col) in enumerate((('NEUTRAL OVERCAST / NO SUN',(180,203,225)),('DIRECTIONAL / 15° SUN',(242,208,158)))):d.text((pad+i*(w+pad),97),tag,font=f(24,True),fill=col)
for i,(cam,mode,desc) in enumerate((('WholeEye','beauty','01  WHOLE / PBR / 1.53 m eye'),('WholeEye','clay','02  WHOLE / CLAY / TEXTURES OFF'),('BondEye','beauty','03  CLOSE / PBR / 1.55 m eye'),('BondEye','clay','04  CLOSE / CLAY / TEXTURES OFF'))):
 y=top+i*(h+rowlabel+pad);d.text((pad,y+5),desc,font=f(19,True),fill=(214,223,230))
 for j,rig in enumerate(('overcast','directional')):
  a=Image.open(p/(cam+'-'+rig+'-'+mode+'.jpg')).convert('RGB');assert a.size==(w,h);canvas.paste(a,(pad+j*(w+pad),y+rowlabel))
y=height-footer+8;d.text((pad,y),'356 local physical shadow pairs • Close clay contrast median 2.6 → 34.9 digital levels • 8/8 limited masonry exposure gates',font=f(17,True),fill=(240,243,245));d.text((pad,y+30),'Original held architecture unchanged. Geometry-only clay / exact source PBR. Diagnostic fixture lacks full street or ground.',font=f(17),fill=(176,188,198));canvas.save(p/'R-LIGHT-002-actual-matched-daylight-study.jpg',quality=92,subsampling=0,optimize=True)
