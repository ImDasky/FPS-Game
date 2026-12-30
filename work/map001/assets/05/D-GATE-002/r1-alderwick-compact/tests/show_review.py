from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys
r,p=map(Path,sys.argv[1:3]);s=r/'previews';im=Image.new('RGB',(940,1310),(22,26,27));d=ImageDraw.Draw(im)
font=lambda n,b=False:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else'')+'.ttf',n)
d.text((22,16),'ALDERWICK',font=font(36,True),fill=(240,243,236));d.text((277,27),'R1 | permanently open civic ornament',font=font(21),fill=(207,215,209))
def put(n,x,y,w,h):
 im.paste(Image.open(s/n).convert('RGB').resize((w,h),Image.Resampling.LANCZOS),(x,y))
put('01-actual-player-eye.jpg',22,75,896,723)
d.text((22,809),'Actual player-eye source; original sidewalk and clear route',font=font(20),fill=(220,224,215))
for x,n,tag in [(22,'02-matched-true-gray.jpg','Actual clay | no maps'),(478,'03-actual-ornament-close.jpg','Actual crest close-up | held')]:
 put(n,x,853,440,355);d.text((x,1214),tag,font=font(17),fill=(223,226,219))
d.text((22,1260),'Real source model and CPU renders. Whole artwork held for unclear crest and metal finish.',font=font(15),fill=(205,187,159));d.text((22,1283),'Decorative open game environment art, not a functional gate mechanism.',font=font(14),fill=(183,192,187));im.save(p,quality=88,optimize=True,subsampling=0)
