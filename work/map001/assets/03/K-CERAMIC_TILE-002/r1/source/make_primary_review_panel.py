"""Contact sheet of actual CPU Cycles captures only. Fit each complete source camera frame, no sharpening, retouching or AI illustration; no GPU capture claims."""
from pathlib import Path
import hashlib,json
from PIL import Image,ImageDraw,ImageFont,ImageOps
r=Path(__file__).resolve().parents[1];p=r/'previews/registered-source'; out=r/'previews/Bramridge-R1-Actual-Matched-PBR-Clay-Flat.jpg'
cells=[('01-actual-player-eye.jpg','01  AT PLAYER HEIGHT','Camera at 1.65 m · 2.26 m source period'),('03-actual-registered-joint-pbr.jpg','02  GRAZING CLOSE-UP','Camera ~32 cm from the registered joint'),('04-matched-actual-joint-clay.jpg','03  SAME GEOMETRY, SOLID GRAY','No texture or normal map · 15° directional sunlight'),('05-exact-flat-no-map-control.jpg','04  FLAT NEGATIVE CONTROL','Same gray, camera and light · displacement removed')]
w=1380;g=22;h=1110;cw=(w-3*g)//2;ih=431; x0=g;y0=101;rh=484
im=Image.new('RGB',(w,h),'#181a1c');d=ImageDraw.Draw(im);fonts=Path('/usr/share/fonts/truetype/dejavu'); get=lambda n,sz:ImageFont.truetype(str(fonts/n),sz);bold=lambda z:get('DejaVuSans-Bold.ttf',z);reg=lambda z:get('DejaVuSans.ttf',z)
d.text((22,11),'BRAMRIDGE  /  UNGLAZED QUARRY FLOOR',font=bold(33),fill='#f5f1ea');d.text((23,57),'K-CERAMIC_TILE-002     •     Actual source mesh and licensed surface     •     R1 inspection',font=reg(19),fill='#d3c4b2')
hashes=[]
for i,(f,head,sub) in enumerate(cells):
 a=Image.open(p/f).convert('RGB');s=ImageOps.contain(a,(cw,ih),Image.Resampling.LANCZOS);x=x0+(cw+g)*(i%2);y=y0+rh*(i//2);d.rectangle((x,y,x+cw-1,y+ih-1),fill='#101113');im.paste(s,(x+(cw-s.width)//2,y+(ih-s.height)//2));d.text((x,y+ih+3),head,font=bold(19),fill='#f3eee6');d.text((x,y+ih+26),sub,font=reg(15),fill='#cfbbab');hashes.append({'source':'previews/registered-source/'+f,'sha256':hashlib.sha256((p/f).read_bytes()).hexdigest()})
d.line((22,1071,w-22,1071),fill='#4c4945');d.text((22,1080),'CPU Cycles render of the actual source mesh. Godot geometry checked separately; not a Godot GPU screenshot.',font=reg(16),fill='#b5b6b4')
im.save(out,quality=89,optimize=True,subsampling=0); assert out.stat().st_size<650000; (r/'evidence/actual-review-panel-sources.json').write_text(json.dumps({'panel':'previews/'+out.name,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'bytes':out.stat().st_size,'source_frames':hashes,'scope':'Only complete actual source frames, aspect fit and text labels. No artificial texture or enhancement.'},indent=2)+'\n');print(out,out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
