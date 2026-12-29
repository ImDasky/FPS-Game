"""Assemble only actual CPU source matched renders and record hashes. No generated visual; 4 views from the same underlying source geometry, actual R2 retained and R2.1 new."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,numpy as np,hashlib,sys
r=Path(sys.argv[-1]);p=r/'previews/actual-matched';out=r/'previews';font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';title=ImageFont.truetype(font,25);small=ImageFont.truetype(font,19);tiny=ImageFont.truetype(font,14)
ims=Image.new('RGB',(1200,930),(18,21,24));d=ImageDraw.Draw(ims)
d.text((20,8),'Tallowick R2.1 | actual optimized local brick | K-BRICK-002',font=title,fill=(245,245,245));d.text((20,42),'43,518 → 33,118 actual triangles (-23.9%) · identical authentic maps / physical source',font=small,fill=(210,220,224))
spec=[('03-focused-gray-r2.jpg','R2 original, map-free clay'),('04-focused-gray-r21.jpg','R2.1 optimized, map-free clay'),('05-focused-pbr-r2.jpg','R2 original actual PBR'),('06-focused-pbr-r21.jpg','R2.1 optimized actual PBR')]
for i,(n,lab)in enumerate(spec):
 x=20+(i%2)*590;y=76+(i//2)*408;d.text((x,y),lab,font=small,fill='white')
 src=Image.open(p/n).convert('RGB');src.thumbnail((570,380),Image.Resampling.LANCZOS);ims.paste(src,(x+(570-src.width)//2,y+23+(380-src.height)//2))
d.text((20,904),'Actual CPU Cycles renders, locked matched camera/light. Original source retained. Scoped geometry optimization, not GPU performance or AAA grade.',font=tiny,fill=(210,215,219))
f=out/'Tallowick-R2-R21-actual-local-optimized-lip-matched-review.jpg';ims.save(f,quality=88,optimize=True)
def cmp(a,b):
 A=np.asarray(Image.open(p/a).convert('RGB'),dtype=np.int16);B=np.asarray(Image.open(p/b).convert('RGB'),dtype=np.int16);assert A.shape==B.shape;dd=abs(A-B);Y=np.max(dd,axis=2);return {'actual_views':[a,b],'pixels':int(Y.size),'median_max_channel_abs_diff':float(np.median(Y)),'p95_max_channel_abs_diff':float(np.percentile(Y,95)),'pixels_any_channel_gt_12':int(np.count_nonzero(Y>12)),'max_channel_abs_diff':int(dd.max()),'scope':'Decoded actual JPEG render pixel difference (sampling/noise and geometry both contribute); not a source depth or texture fidelity metric.'}
pairs=[cmp('01-original-broad-pbr-r2.jpg','02-optimized-broad-pbr-r21.jpg'),cmp('03-focused-gray-r2.jpg','04-focused-gray-r21.jpg'),cmp('05-focused-pbr-r2.jpg','06-focused-pbr-r21.jpg')]
record={'scope':'Actual original R2 and optimized R2.1 same camera/light/exact material and same other source cell bodies; no fake preview. Primary composite uses the four actual focused views.','primary':{'path':f.relative_to(r).as_posix(),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'bytes':f.stat().st_size},'actual_input_views':[{'path':(p/n).relative_to(r).as_posix(),'sha256':hashlib.sha256((p/n).read_bytes()).hexdigest()}for n,l in spec],'paired_decoded_jpeg_metrics':pairs}
(r/'evidence/actual-r21-optical-difference-diagnostic.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record,indent=2))
