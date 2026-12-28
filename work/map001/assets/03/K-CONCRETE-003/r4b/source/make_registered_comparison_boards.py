"""Arrange only existing, digest-verified, genuine registered render pixels for visual inspection."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import hashlib,json,sys
r=Path(__file__).resolve().parents[1]; p=r/'previews'
index=json.loads((p/'actual-two-panel-renders.json').read_text())
f={q['name'][:2]:q for q in index['frames']}
def dig(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def image(code):
 q=f[code];path=p/q['name'];assert path.stat().st_size==q['bytes'] and dig(path)==q['sha256']
 return Image.open(path).convert('RGB')
bg=(28,34,36);pale=(225,232,229);mute=(172,188,188);rule=(75,95,93)
def font(sz,b=False):
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',sz)
def txt(d,x,y,s,sz,b=False,c=None):d.text((x,y),s,fill=c or pale,font=font(sz,b))
boards=[]
def finish(im,n,orig,layout):
 dest=p/n;im.save(dest,quality=94,subsampling=0,optimize=True)
 boards.append({'image':n,'bytes':dest.stat().st_size,'sha256':dig(dest),'actual_masters':{f[k]['name']:f[k]['sha256'] for k in orig},'layout':layout});print(n,dest.stat().st_size)
a=Image.new('RGB',(1144,1010),bg);d=ImageDraw.Draw(a)
txt(d,29,17,'Serrin   /   Removing a visible repeat',31,True)
txt(d,31,69,'Cast-concrete material   •   1.536 m across both faces   •   identical light and camera',20,c=mute)
for i,(code,title) in enumerate([('02','Before  /  the original cast repeated on both sides'),('01','After  /  the original cast plus a separately authored neighbour')]):
 y=111+424*i;txt(d,30,y,title,21,True)
 # Panel occupies about x=33:1119, y=79:441; remove only surrounding empty studio background.
 pi=image(code).crop((20,70,1132,450));a.paste(pi,(16,y+36));d.line((16,y+36,1128,y+36),fill=rule)
txt(d,30,972,'Godot-imported geometry and PBR inputs rendered in Blender Cycles CPU. Not an in-game screenshot.',16,c=mute)
finish(a,'Serrin-two-panel-same-camera.jpg',['02','01'],'Same unmodified pixels as the two full eye masters. Identical crop (20,70,1132,450) removes empty studio background; no rescale, hue/contrast change, or overlaid marks on the material.')
if len(f)>=6:
 a=Image.new('RGB',(1144,1004),bg);d=ImageDraw.Draw(a)
 txt(d,29,17,'Serrin   /   What the surface is made of',31,True)
 txt(d,31,67,'Same 24 cm camera setback for all four images. Lower row removes texture and normal maps.',19,c=mute)
 for i,(code,lab) in enumerate([('04','Original  /  photographed surface'),('03','Neighbour  /  photographed surface'),('06','Original  /  textureless clay'),('05','Neighbour  /  textureless clay')]):
  x=22+(i%2)*559;y=111+(i//2)*419;txt(d,x+2,y,lab,19,True)
  pi=image(code);pi.thumbnail((545,382),Image.Resampling.LANCZOS);a.paste(pi,(x+(551-pi.width)//2,y+31));d.line((x,y+414,x+548,y+414),fill=rule)
 txt(d,30,965,'Cycles CPU from measured Godot-imported triangles. The complete map and target GPU have not been tested.',15,c=mute)
 finish(a,'Serrin-two-panel-mineral-and-clay.jpg',['04','03','06','05'],'Full source frames, uniformly reduced only; fixed geometry/camera/light poses. Clay has no textures or normal map.')
(p/'comparison-board-provenance.json').write_text(json.dumps({'purpose':'actual render pixel contact sheets; not concept art','boards':boards},indent=2)+'\n')
