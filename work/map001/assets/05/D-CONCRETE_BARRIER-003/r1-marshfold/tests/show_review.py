from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys
r,p=map(Path,sys.argv[1:3]);f=r/'previews';im=Image.new('RGB',(920,1080),(23,27,28));d=ImageDraw.Draw(im);font=lambda n,b=False:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else'')+'.ttf',n)
d.text((20,12),'MARSHFOLD',font=font(35,True),fill=(236,238,232));d.text((320,25),'curved civic furnishing | R1',font=font(20),fill=(204,211,202))
def put(name,x,y,w,h,label):im.paste(Image.open(f/name).convert('RGB').resize((w,h),Image.Resampling.LANCZOS),(x,y));d.rectangle((x,y+h-25,x+w,y+h),fill=(25,30,30));d.text((x+7,y+h-23),label,font=font(15),fill=(226,229,221))
put('04-actual-player-eye.jpg',20,62,880,582,'Two actual adjoining quarters on exact original stock from player distance')
put('05-actual-reverse.jpg',20,656,430,285,'Actual PBR surface and crown')
put('02-matched-true-gray.jpg',470,656,430,285,'Actual clay, no maps')
d.text((20,954),'Scoped native contact/mesh/assembly pass; whole optical fidelity held.',font=font(17),fill=(225,229,221))
d.text((20,982),'Geometry from actual exported source. No concept, native GPU or measured FPS claim.',font=font(14),fill=(184,193,187));im.save(p,quality=87,subsampling=0,optimize=True)
