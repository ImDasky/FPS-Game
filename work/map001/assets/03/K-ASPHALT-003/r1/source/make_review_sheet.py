from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys,json,hashlib,numpy as np
r=Path(sys.argv[-1]);p=r/'previews/registered-source';O=r/'previews'
rows=[
 ('01-actual-player-eye.jpg','01  Actual eye-height dry patched road'),
 ('07-measured-scar-pbr.jpg','07  Actual source material, measured scar'),
 ('08-measured-scar-real-gray.jpg','08  Real mesh, gray/no maps'),
 ('09-measured-scar-flat-gray-control.jpg','09  Exact camera/light, flat no-map control')]
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';t=ImageFont.truetype(font,25);small=ImageFont.truetype(font,17);tiny=ImageFont.truetype(font,14)
im=Image.new('RGB',(1200,930),(18,21,24));d=ImageDraw.Draw(im);d.text((20,10),'Fenbridge R1 • K-ASPHALT-003 • Actual source geometry',font=t,fill=(243,245,248));d.text((20,43),'Physical scar verified; asphalt identity and whole art held for review',font=small,fill=(248,188,120))
for i,(n,lab)in enumerate(rows):
 x=20+(i%2)*590;y=76+(i//2)*408;d.text((x,y),lab,font=small,fill='white')
 src=Image.open(p/n).convert('RGB');src.thumbnail((570,380),Image.Resampling.LANCZOS);im.paste(src,(x+(570-src.width)//2,y+23+(380-src.height)//2))
d.text((20,904),'Actual CPU Cycles source renders. Scar center-to-ring = -5.457 mm on exported Near mesh; no Godot GPU claim.',font=tiny,fill=(195,204,212))
f=O/'Fenbridge-R1-actual-physical-scar-and-material-held-review.jpg';im.save(f,quality=88,optimize=True)
def diagnostic(a,b):
 A=np.asarray(Image.open(p/a).convert('L'),dtype=np.int16);B=np.asarray(Image.open(p/b).convert('L'),dtype=np.int16)
 assert A.shape==B.shape
 D=abs(A-B);return {'view_pair':[a,b],'pixels':int(D.size),'abs_luma_gt_1':int(np.count_nonzero(D>1)),'max_abs_luma':int(D.max()),'mean_abs_luma':float(D.mean()),'scope':'Decoded JPEG luma only; not geometric metrology or renderer performance.'}
diag={'scope':'Actual source CPU matched clay and true planar negative. Gray both with all PBR maps disabled. Source relief visually subtle but actual triangle depth independently measured. Not whole AAA pass.','primary_visual':{'path':f.relative_to(r).as_posix(),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'bytes':f.stat().st_size},'matched_luma_diagnostics':[diagnostic('03-matched-real-clay-no-maps.jpg','04-matched-flat-negative.jpg'),diagnostic('08-measured-scar-real-gray.jpg','09-measured-scar-flat-gray-control.jpg')],'source_preview_inputs':[{'file':n,'sha256':hashlib.sha256((p/n).read_bytes()).hexdigest()}for n,l in rows]}
(r/'evidence/actual-gray-flat-matched-optical-diagnostic.json').write_text(json.dumps(diag,indent=2)+'\n')
print(diag)
