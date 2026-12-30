from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys
r,p=map(Path,sys.argv[1:3]);f=r/'previews';im=Image.new('RGB',(1080,850),(23,27,28));d=ImageDraw.Draw(im);font=lambda n,b=False:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else'')+'.ttf',n)
d.text((20,10),'CURB LIP R3',font=font(34,True),fill=(236,238,232));d.text((300,24),'same source camera | targeted center alternate',font=font(20),fill=(204,211,202))
def put(n,x,y,w,h,label):im.paste(Image.open(f/n).convert('RGB').resize((w,h),Image.Resampling.LANCZOS),(x,y));d.rectangle((x,y+h-24,x+w,y+h),fill=(25,30,30));d.text((x+8,y+h-22),label,font=font(15),fill=(226,229,221))
put('01-original-actual-pbr.jpg',20,65,510,337,'Original native source PBR')
put('02-corrected-actual-pbr.jpg',550,65,510,337,'Exact corrected native source PBR')
put('03-original-actual-clay.jpg',20,414,510,337,'Original actual geometry gray, no maps')
put('04-corrected-actual-clay.jpg',550,414,510,337,'Corrected actual geometry gray, no maps')
d.text((20,762),'At original target station: visual-to-native collider gap 67.99 → 6.99 mm. Collider unchanged.',font=font(18),fill=(225,229,221))
d.text((20,793),'Actual direct source 4116/4116; full old assembly replay 6732/6732; native 1002/1002 ×4.',font=font(16),fill=(203,212,205))
d.text((20,821),'Scoped correction only. Original stock and other joints preserved. Actual Blender CPU source, not Godot GPU.',font=font(14),fill=(184,193,187));im.save(p,quality=88,subsampling=0,optimize=True)
