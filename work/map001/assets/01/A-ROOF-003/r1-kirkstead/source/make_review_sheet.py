from pathlib import Path
import sys,hashlib,json
from PIL import Image,ImageDraw,ImageFont
A=Path(sys.argv[1]);out=Path(sys.argv[2]);I=Image.new('RGB',(1040,1950),(22,27,29));d=ImageDraw.Draw(I);fg=(242,241,230);sub=(177,191,185);accent=(226,182,123)
def t(x,y,s,sz=23,col=fg,b=False):d.text((x,y),s,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else '')+'.ttf',sz),fill=col)
def img(n,x,y,w):
 p=A/(n+'.jpg');h=json.loads(p.with_suffix('.json').read_text());assert hashlib.sha256(p.read_bytes()).hexdigest()==h['sha256'];m=Image.open(p).convert('RGB');q=round(w*m.height/m.width);I.paste(m.resize((w,q),Image.Resampling.LANCZOS),(x,y));return q
t(35,28,'MAP 001   /   ROOF INTERIOR FIELD',21,accent,True);t(35,63,'Kirkstead',48,fg,True);t(35,125,'4 × 4 m kit  /  actual layered seam and raised pavers',26,sub)
h=img('Eye-beauty',35,180,970);y=180+h+21
t(35,y,'ACTUAL LAPPED MEMBRANE EDGE AT IDENTICAL CAMERA',22,accent,True);y+=42
h=img('TrueLip-beauty',35,y,471);img('TrueLip-clay-reverse',534,y,471);y+=h+8;t(35,y,'PBR  /  adapted mineral scan',22);t(534,y,'Clay  /  reversed sun',22);y+=54
t(35,y,'REAL CHAMFERED PAVERS AND REMOVED-PAVER CONTROL',21,accent,True);y+=42
h=img('PaverEdge-clay',35,y,471);img('PaverEdge-clay-no-paver',534,y,471);y+=h+8;t(35,y,'Built geometry  /  texture maps off',21);t(534,y,'Control  /  pavers and seats removed',20);y+=49
t(35,y,'Godot imported geometry, CPU Cycles render. Not native GPU pixels.',20,sub)
I.crop((0,0,1040,y+56)).save(out,quality=87,progressive=True,optimize=True);assert out.stat().st_size<=550000;print(out.name,out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
