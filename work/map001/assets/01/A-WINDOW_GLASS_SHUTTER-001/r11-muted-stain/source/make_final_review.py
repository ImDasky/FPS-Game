from pathlib import Path
import sys,hashlib,json
from PIL import Image,ImageDraw,ImageFont
D,F,OUT=map(Path,sys.argv[1:]);im=Image.new('RGB',(1140,1650),(22,27,30));draw=ImageDraw.Draw(im);fg=(242,241,230);quiet=(176,192,184);accent=(228,183,119)
def tx(x,y,s,n=23,c=fg,b=False):draw.text((x,y),s,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else '')+'.ttf',n),fill=c)
def pic(B,n,x,y,w):
 p=B/(n+'.jpg');r=json.loads(p.with_suffix('.json').read_text());assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256'];a=Image.open(p).convert('RGB');h=round(w*a.height/a.width);im.paste(a.resize((w,h),Image.Resampling.LANCZOS),(x,y));return h
tx(35,25,'MAP 001  /  FAÇADE ACCESSORIES',20,accent,True);tx(35,60,'Aldwych louvred shutters',46,fg,True);tx(35,121,'36 real timber louvres · restrained stain revision',28,quiet)
tx(35,174,'ACTUAL SAME-CAMERA ORIGINAL / WARM R1 / MUTED R1.1',22,accent,True)
h=pic(D,'Eye-beauty-bare-control',35,215,345);pic(D,'Eye-beauty',397,215,345);pic(F,'Eye-beauty',759,215,345);y=215+h+10
tx(35,y,'Original bare wall',21);tx(397,y,'Warm stain R1',21);tx(759,y,'Muted stain R1.1',21);y+=53
tx(35,y,'EXACT SAME GRAIN, GEOMETRY AND EXPOSURE',22,accent,True);y+=41
h=pic(D,'SlatEye-beauty',35,y,518);pic(F,'SlatEye-beauty',586,y,518);y+=h+9;tx(35,y,'R1 / original orange-brown',21);tx(586,y,'R1.1 / restrained brown',21);y+=52
tx(35,y,'REVERSED LIGHTING PROVES TRUE CAST SLAT SHADOWS',22,accent,True);y+=42
h=pic(D,'SlatEye-clay',35,y,518);pic(D,'SlatEye-clay-reverse',586,y,518);y+=h+8;tx(35,y,'Clay / original sun',21);tx(586,y,'Same clay / reversed sun',21);y+=48
tx(35,y,'Real Godot source mesh and camera · CPU Cycles · native optics not certified.',20,quiet)
im.crop((0,0,1140,y+57)).save(OUT,quality=89,optimize=True,progressive=True);assert OUT.stat().st_size<=350000;print(OUT.stat().st_size,hashlib.sha256(OUT.read_bytes()).hexdigest())
