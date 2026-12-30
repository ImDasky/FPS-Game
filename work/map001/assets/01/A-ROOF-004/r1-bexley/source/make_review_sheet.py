"""Lay out genuine source camera frames without recoloring/repainting them."""
from pathlib import Path
import sys,json,hashlib
from PIL import Image,ImageDraw,ImageFont
D=Path(sys.argv[1]);out=Path(sys.argv[2]);im=Image.new('RGB',(1040,2100),(22,27,29));draw=ImageDraw.Draw(im);pale=(241,240,231);quiet=(174,189,180);accent=(228,183,119)
def tx(x,y,s,fs=23,c=pale,b=False):draw.text((x,y),s,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else '')+'.ttf',fs),fill=c)
def pic(n,x,y,w):
 f=D/(n+'.jpg');q=json.loads(f.with_suffix('.json').read_text());assert hashlib.sha256(f.read_bytes()).hexdigest()==q['sha256'];p=Image.open(f).convert('RGB');H=round(w*p.height/p.width);im.paste(p.resize((w,H),Image.Resampling.LANCZOS),(x,y));return H
tx(35,25,'MAP 001   /   ORIGINAL ROOF KIT',20,accent,True);tx(35,61,'Bexley rooflight',46,pale,True);tx(35,122,'Two fixed glazed panes over a genuine recessed opening',25,quiet)
h=pic('RoomOpenRoofEye-beauty',35,177,970);y=177+h+20
tx(35,y,'ORIGINAL INTERIOR KIT + ACTUAL APERTURE',22,accent,True);y+=42
h=pic('RoomEye-beauty-fill',35,y,471);pic('RoomEdgeEye-beauty',534,y,471);y+=h+8
tx(35,y,'Actual room / neutral side fill',20);tx(534,y,'At the actual frame and curb',20);y+=52
tx(35,y,'MATCHED GRAY FORM / OPEN-APERTURE CONTROL',22,accent,True);y+=42
h=pic('UnderEye-clay',35,y,471);pic('UnderEye-clay-glass-removed',534,y,471);y+=h+8
tx(35,y,'Gray solid-pane inspection',21);tx(534,y,'Control / only glass disabled',21);y+=48
tx(35,y,'Real Godot source geometry · CPU Cycles glass optical approximation.',20,quiet)
im.crop((0,0,1040,y+56)).save(out,quality=87,optimize=True,progressive=True);assert out.stat().st_size<=350000;print(out.name,out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
