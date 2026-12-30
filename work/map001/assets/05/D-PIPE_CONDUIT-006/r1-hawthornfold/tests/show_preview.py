from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys
r,out=map(Path,sys.argv[1:3]);p=r/'previews';im=Image.new('RGB',(990,1090),(23,28,29));d=ImageDraw.Draw(im)
font=lambda n,b=False:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else'')+'.ttf',n)
d.text((22,13),'HAWTHORNFOLD',font=font(35,True),fill=(238,241,233));d.text((380,26),'R1.1  |  Sealed decorative corner',font=font(23),fill=(204,213,208))
def place(f,x,y,w,h):
 p2=Image.open(p/f).convert('RGB');im.paste(p2.resize((w,h),Image.Resampling.LANCZOS),(x,y))
place('final-fit/01-three-quarter.jpg',22,68,946,650)
d.text((22,728),'Actual final native export seated against original Wicklow',font=font(19),fill=(220,227,220))
place('02-matched-true-clay.jpg',22,765,464,312);place('final-fit/04-reverse-grazing.jpg',502,765,464,312)
d.rectangle((22,1045,486,1077),fill=(24,31,32));d.rectangle((502,1045,966,1077),fill=(24,31,32));d.text((35,1050),'True clay | maps disabled',font=font(17),fill=(233,236,231));d.text((516,1050),'Final reverse angle | material hold',font=font(17),fill=(233,236,231))
im.save(out,quality=89,subsampling=0,optimize=True)
