from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys
r,p=map(Path,sys.argv[1:3]);f=r/'previews';im=Image.new('RGB',(1080,875),(23,27,28));d=ImageDraw.Draw(im);font=lambda n,b=False:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else'')+'.ttf',n)
d.text((20,10),'PAIRED PORT R5',font=font(34,True),fill=(236,238,232));d.text((390,24),'both matching half-joints together',font=font(20),fill=(204,211,202))
def put(n,x,y,w,h,label):
 im.paste(Image.open(f/n).convert('RGB').resize((w,h),Image.Resampling.LANCZOS),(x,y));d.rectangle((x,y+h-24,x+w,y+h),fill=(25,30,30));d.text((x+8,y+h-22),label,font=font(15),fill=(226,229,221))
put('01-R4-paired-north-clay.jpg',20,65,510,337,'North mixed Far/Near: R4 both original halves')
put('02-R5-paired-north-clay.jpg',550,65,510,337,'North mixed Far/Near: R5 both corrected')
put('03-R4-paired-south-pbr.jpg',20,414,510,337,'South mixed Near/Far: R4 both original halves')
put('04-R5-paired-south-pbr.jpg',550,414,510,337,'South mixed Near/Far: R5 both corrected')
d.text((20,762),'Paired external front gap 67.99 → 6.99 mm; R4 interiors and original collider preserved.',font=font(17),fill=(225,229,221))
d.text((20,790),'R5-to-R5 exact mate: 0 mm source delta. Wrong R5-to-R4 old mate: 61–80mm mismatch.',font=font(17),fill=(203,212,205))
d.text((20,819),'8255 actual source checks; full civic 6732; native1321 ×4. Paired-only, whole stock art held.',font=font(14),fill=(184,193,187));im.save(p,quality=88,subsampling=0,optimize=True)
