from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys
r,p=map(Path,sys.argv[1:3]);f=r/'previews';im=Image.new('RGB',(1080,865),(23,27,28));d=ImageDraw.Draw(im);font=lambda n,b=False:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else'')+'.ttf',n)
d.text((20,10),'CURB LIP R4',font=font(34,True),fill=(236,238,232));d.text((300,24),'two additional exact interior mortar returns',font=font(20),fill=(204,211,202))
def put(n,x,y,w,h,label):
 im.paste(Image.open(f/n).convert('RGB').resize((w,h),Image.Resampling.LANCZOS),(x,y));d.rectangle((x,y+h-24,x+w,y+h),fill=(25,30,30));d.text((x+8,y+h-22),label,font=font(15),fill=(226,229,221))
put('01-R3-previous-interior1-clay.jpg',20,65,510,337,'Interior -1: previous R3 actual clay')
put('02-R4-corrected-interior1-clay.jpg',550,65,510,337,'Interior -1: R4 actual clay, no maps')
put('03-R3-previous-interior3-pbr.jpg',20,414,510,337,'Interior -3: previous R3 actual PBR')
put('04-R4-corrected-interior3-pbr.jpg',550,414,510,337,'Interior -3: R4 actual PBR')
d.text((20,762),'All 3 interiors now 6.99–9.41mm actual visual vs unchanged native collider gap.',font=font(18),fill=(225,229,221))
d.text((20,791),'Original external ports untouched; existing 67.99mm front-lip discrepancy remains.',font=font(17),fill=(203,212,205))
d.text((20,822),'10,859 actual source checks, complete civic 6,732, native 1,158 ×4. Scoped correction, not whole-stock approval.',font=font(14),fill=(184,193,187));im.save(p,quality=88,subsampling=0,optimize=True)
