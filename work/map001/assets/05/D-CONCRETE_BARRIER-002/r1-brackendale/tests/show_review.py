from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys
r,p=map(Path,sys.argv[1:3]);f=r/'previews';im=Image.new('RGB',(940,1392),(23,27,28));d=ImageDraw.Draw(im);font=lambda n,b=False:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else'')+'.ttf',n)
d.text((22,15),'BRACKENDALE',font=font(35,True),fill=(236,238,232));d.text((359,27),'1m civic module | source R1',font=font(22),fill=(204,211,202))
def put(name,x,y,w,h):im.paste(Image.open(f/name).convert('RGB').resize((w,h),Image.Resampling.LANCZOS),(x,y))
put('04-actual-player-eye-assembly.jpg',22,71,896,605)
d.text((24,685),'Three real 1 m pieces on existing sidewalk from player height',font=font(20),fill=(225,229,221))
for x,y,name,lab in [(22,725,'01-actual-three-quarter.jpg','Actual PBR close'),(478,725,'02-matched-true-gray.jpg','Actual clay, no maps'),(22,1047,'03-actual-zero-height-relief-gray.jpg','Matched real zero-height control'),(478,1047,'05-actual-reverse-angle.jpg','Actual reversed key')]:
 put(name,x,y,436,294);d.rectangle((x,y+267,x+436,y+294),fill=(25,30,30));d.text((x+8,y+271),lab,font=font(15),fill=(226,229,221))
d.text((22,1362),'Physical form verified; whole art held for upper transition facets and uniformity. Blender actual exported geometry.',font=font(13),fill=(184,193,187));im.save(p,quality=88,subsampling=0,optimize=True)
