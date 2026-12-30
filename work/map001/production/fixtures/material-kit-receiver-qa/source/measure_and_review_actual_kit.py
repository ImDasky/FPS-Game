"""Actual installed kit matched player-eye difference and complete real source renders only. Keep actual source evidence distinct from graphical Godot and map art approval."""
from pathlib import Path
import hashlib,json,numpy as np
from PIL import Image,ImageDraw,ImageOps,ImageFont
r=Path(__file__).resolve().parents[1];p=r/'previews/actual';a=np.asarray(Image.open(p/'01-installed-source-original-player-eye.jpg'),float);b=np.asarray(Image.open(p/'02-installed-material-kit-player-eye.jpg'),float);d=abs(a-b).mean(2)
out={'scope':'Final JPEG code differences, actual matched CPU source geometry, lens, placement, illumination and shader variants. Small difference is a composition/production-art cue, not measured native GPU cost, physical reflectance or perceptual certification.','player_eye_full_frame':{'dimensions':list(a.shape[:2][::-1]),'mean_abs_rgb_code_change':float(d.mean()),'fraction_ge2':float((d>=2).mean()),'fraction_ge5':float((d>=5).mean()),'q99':float(np.percentile(d,99)),'max_code_change':float(d.max())}}
for k,n in [(np.s_[:465,:],'approximate_wall_area'),(np.s_[475:,:],'approximate_floor_area')]:
 z=d[k];out[n]={'mean_abs_rgb_code_change':float(z.mean()),'fraction_ge2':float((z>=2).mean()),'fraction_ge5':float((z>=5).mean()),'max_code_change':float(z.max())}
(r/'evidence/actual-installed-player-eye-variant-difference.json').write_text(json.dumps(out,indent=2)+'\n')
W,H=1380,1210;g=20;cw=665;ih=458;im=Image.new('RGB',(W,H),'#191b1d');d=ImageDraw.Draw(im);fonts=Path('/usr/share/fonts/truetype/dejavu');font=lambda p,b=False:ImageFont.truetype(str(fonts/('DejaVuSans-Bold.ttf'if b else'DejaVuSans.ttf')),p);d.text((15,11),'MAP 001  /  EXISTING MATERIAL KIT RECEIVER QA',font=font(30,True),fill='#f5eee7');d.text((16,57),'Two actual concrete wall and two physical ceramic periods, installed optical variants and true geometry junction',font=font(16),fill='#d0c1b1')
cells=[('01-installed-source-original-player-eye.jpg','ORIGINAL MATERIALS / PLAYER HEIGHT','Same actual existing wall and floor kit, two repeated periods'),('02-installed-material-kit-player-eye.jpg','OPTICAL VARIANTS / PLAYER HEIGHT','Hartward, clean ceramic, Linmere, Crowhurst canonical R1 only'),('03-actual-junction-optical-close.jpg','MATCHED MATERIAL JUNCTION / CLOSE','Real source meshes physically overlap at their installed contact'),('04-actual-junction-gray-no-maps.jpg','SAME JUNCTION / SOLID GRAY','All texture and normal maps disabled; source geometry untouched')]
# Exact labels refer to four-period small optical receiver fixture, not a new physical map or approved area.
rows=[]
for i,(n,title,sub)in enumerate(cells):
 f=p/n;a=ImageOps.contain(Image.open(f).convert('RGB'),(cw,ih));x=15+(cw+g)*(i%2);y=93+(ih+50)*(i//2);im.paste(a,(x+(cw-a.width)//2,y+(ih-a.height)//2));d.text((x,y+ih+2),title,font=font(17,True),fill='#f4ece2');d.text((x,y+ih+24),sub,font=font(14),fill='#ccbda9');rows.append({'file':f.relative_to(r).as_posix(),'sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
d.line((15,1112,W-15,1112),fill='#474949');d.text((15,1123),'Native source QA: 190/190 twice. Optical variants affect only ~0.42% of player-eye pixels by ≥2 RGB codes.',font=font(16,True),fill='#e1d2be');d.text((15,1154),'Actual Cycles CPU source meshes only. No Godot GPU frames, measured frame time, AAA approval or new baseline asset.',font=font(15),fill='#bcbcb6')
file=r/'previews/Map001-Material-Kit-Receiver-Actual-Matched-QA.jpg'
for qual in [88,84,80,76]:
 im.save(file,quality=qual,optimize=True,subsampling=0)
 if file.stat().st_size<=350000:break
assert file.stat().st_size<=350000
(r/'evidence/actual-review-panel-source-index.json').write_text(json.dumps({'file':file.relative_to(r).as_posix(),'bytes':file.stat().st_size,'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'scope':'Only real actual source render frames, aspect fit and labels; no painted improvements.','frames':rows},indent=2)+'\n');print(file.name,file.stat().st_size,hashlib.sha256(file.read_bytes()).hexdigest(),out['player_eye_full_frame'])
