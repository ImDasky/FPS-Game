"""Layout actual captured image bodies without retouching or changing their field of view. Preserve the original image aspect ratio of each square-pixel capture. Usage python make_review_sheet.py <capture directory> <output.jpg>."""
from pathlib import Path
import sys,hashlib,json
from PIL import Image,ImageDraw,ImageFont
P=Path(sys.argv[1]);T=Path(sys.argv[2]);W,H=1040,1990;canvas=Image.new('RGB',(W,H),(23,28,30));draw=ImageDraw.Draw(canvas)
def font(fs,b=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',fs)
body=(239,239,230);sub=(178,192,184);trim=(228,183,119)
def txt(x,y,s,n=22,col=body,b=False):draw.text((x,y),s,font=font(n,b),fill=col)
def pic(name,x,y,w):
 p=P/(name+'.jpg');r=json.loads(p.with_suffix('.json').read_text());assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
 im=Image.open(p).convert('RGB');ww,hh=im.size;h=round(w*hh/ww);canvas.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y));return h
txt(36,26,'MAP 001   /   ARCHITECTURE',21,trim,True);txt(34,59,'Cairnwell service soffit',46,body,True)
txt(36,121,'4 m × 4 m cast-concrete bay   ·   181 mm downstand',25,sub)
h=pic('RoomEye-beauty',36,177,968);yy=177+h+18
txt(36,yy,'TWO VIEWS OF THE SAME 14 mm FORMED JOINT',20,trim,True);yy+=41
hs=pic('JointEye-beauty',36,yy,469);pic('JointEye-clay',535,yy,469);yy+=hs+8
txt(36,yy,'PBR  /  shared concrete scan',22,body);txt(535,yy,'Clay  /  no texture or normal maps',22,body);yy+=53
txt(36,yy,'STRUCTURE CHECK AT IDENTICAL CAMERA AND LIGHT',20,trim,True);yy+=42
hs=pic('BeamEye-clay',36,yy,469);pic('BeamEye-clay-flat-control',535,yy,469);yy+=hs+8
txt(36,yy,'As modeled  /  181 mm beam',22,body);txt(535,yy,'Control  /  beam removed',22,body);yy+=52
txt(36,yy,'Actual Godot geometry and cameras, rendered in Blender CPU Cycles.',20,sub)
canvas=canvas.crop((0,0,W,yy+56));T.parent.mkdir(exist_ok=True,parents=True);canvas.save(T,quality=87,optimize=True,progressive=True);assert T.stat().st_size<=600000;print(T.name,canvas.size,T.stat().st_size,hashlib.sha256(T.read_bytes()).hexdigest())
