"""Compose actual before/after and clay images with no repaint or new visual content."""
from pathlib import Path
import sys,hashlib,json
from PIL import Image,ImageDraw,ImageFont
D=Path(sys.argv[1]);p=Path(sys.argv[2]);img=Image.new('RGB',(1040,1860),(22,27,29));draw=ImageDraw.Draw(img);fg=(242,241,230);sub=(178,192,183);accent=(227,182,121)
def t(x,y,s,n=22,c=fg,b=False):draw.text((x,y),s,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else '')+'.ttf',n),fill=c)
def v(n,x,y,w):
 f=D/(n+'.jpg');r=json.loads(f.with_suffix('.json').read_text());assert hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256'];i=Image.open(f).convert('RGB');h=round(w*i.height/i.width);img.paste(i.resize((w,h),Image.Resampling.LANCZOS),(x,y));return h
t(36,25,'MAP 001   /   FAÇADE ACCESSORY',20,accent,True);t(36,61,'Aldwych louvred shutters',42,fg,True);t(36,119,'36 real timber louvres, original Ridgemere wall unchanged',25,sub)
t(36,174,'SAME NATIVE CAMERA / ACTUAL ORIGINAL WALL',22,accent,True)
h=v('Eye-beauty-bare-control',35,216,470);v('Eye-beauty',535,216,470);y=216+h+10;t(35,y,'Original bare wall',21);t(535,y,'Stationary timber pair installed',21);y+=52
t(35,y,'ACTUAL STILE, WOOD GRAIN AND MOUNTED SLAT DEPTH',22,accent,True);y+=42
h=v('SeatEye-beauty',35,y,470);v('SeatEye-clay',535,y,470);y+=h+9;t(35,y,'Shared licensed wood & metal stock',20);t(535,y,'Actual gray clay / no maps',20);y+=52
t(35,y,'GEOMETRY CONTROL / GENUINELY OPEN LOUVRES',22,accent,True);y+=42
h=v('SlatEye-clay',35,y,470);v('SlatEye-clay-louvre-removed',535,y,470);y+=h+8;t(35,y,'Real modeled depth',21);t(535,y,'Control / slats removed only',21);y+=50
t(35,y,'Actual Godot imported source geometry · CPU Cycles (not GPU pixels).',19,sub)
img.crop((0,0,1040,y+54)).save(p,quality=89,optimize=True,progressive=True);assert p.stat().st_size<=350000;print(p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest())
