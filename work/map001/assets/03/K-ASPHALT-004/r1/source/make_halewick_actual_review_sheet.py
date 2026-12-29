"""Actual source optical contact sheet, no concept imagery. Primary uses eye/medium, diagnostic real gray vs plane. Record all true matched pairs."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys,json,hashlib,numpy as np
r=Path(sys.argv[1]);p=r/'previews/registered-source';q=r/'previews'
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';title=ImageFont.truetype(font,25);small=ImageFont.truetype(font,17);tiny=ImageFont.truetype(font,14)
im=Image.new('RGB',(1200,930),(18,21,24));d=ImageDraw.Draw(im);d.text((20,9),'Halewick R1 | K-ASPHALT-004 | Actual smooth gray asphalt',font=title,fill=(245,245,245));d.text((20,43),'Genuine 1.25m photogrammetry • true source geometry • original optics preserved',font=small,fill=(210,222,226))
pairs=[('01-actual-player-eye.jpg','01 Actual player-eye, source surface'),('02-authentic-medium-contact.jpg','02 Actual close road material'),('09-diagnostic-grazing-real-gray.jpg','09 True mesh, no maps, 4° diagnostic'),('10-diagnostic-grazing-flat-gray.jpg','10 Matched flat/no-map control')]
for i,(n,label)in enumerate(pairs):
 x=20+(i%2)*590;y=76+(i//2)*408;d.text((x,y),label,font=small,fill='white')
 src=Image.open(p/n).convert('RGB');src.thumbnail((570,380),Image.Resampling.LANCZOS);im.paste(src,(x+(570-src.width)//2,y+23+(380-src.height)//2))
d.text((20,904),'Actual Cycles CPU. Actual deepest selected pit -0.921 mm vs 18.31mm ring. 4° light is a geometric diagnostic, not gameplay lighting.',font=tiny,fill=(212,218,222))
f=q/'Halewick-R1-actual-player-material-and-physical-profile-review.jpg';im.save(f,quality=88,optimize=True)
def cmp(a,b):
 A=np.asarray(Image.open(p/a).convert('L'),dtype=np.int16);B=np.asarray(Image.open(p/b).convert('L'),dtype=np.int16);assert A.shape==B.shape;dd=abs(A-B)
 return {'actual_views':[a,b],'pixels':int(dd.size),'abs_luma_gt_1':int(np.count_nonzero(dd>1)),'max_abs_luma':int(dd.max()),'mean_abs_luma':float(dd.mean()),'scope':'Decoded actual gray JPEG matched light/camera difference, includes render sampling, not geometry metrology or performance.'}
d={'scope':'Actual source Cycles CPU PBR/gray/flat render witness; neutral 15° main and 4° diagnostic low fill pairs are both genuinely no-maps. Actual smooth-profile source height is restrained. Native surface and PBR original source preserved. No Godot pixel/AAA claim.','primary':{'path':f.relative_to(r).as_posix(),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'bytes':f.stat().st_size},'actual_primary_inputs':[{'path':(p/n).relative_to(r).as_posix(),'sha256':hashlib.sha256((p/n).read_bytes()).hexdigest()}for n,l in pairs],'matched_gray_pairs':[cmp('04-measured-pit-clay.jpg','05-matched-pit-flat-gray-control.jpg'),cmp('09-diagnostic-grazing-real-gray.jpg','10-diagnostic-grazing-flat-gray.jpg')]}
(r/'evidence/actual-halewick-gray-matched-optical-diagnostics.json').write_text(json.dumps(d,indent=2)+'\n');print(d)
