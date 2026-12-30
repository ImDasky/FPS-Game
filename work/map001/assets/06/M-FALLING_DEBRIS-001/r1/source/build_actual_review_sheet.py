from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
import numpy as np,json,hashlib
r=Path(__file__).resolve().parents[1];p=r/'previews';m=json.loads((r/'evidence/optical-exact-restore.json').read_text())['active_exact_restore'];o=Image.new('RGB',(1100,1082),(24,28,30));d=ImageDraw.Draw(o);font=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',s)
def put(x,y,t,s=15,c=(219,222,218)):d.text((x,y),t,font=font(s),fill=c)
put(16,9,'ASHBROOK / matte mineral flake art',28,(246,240,227));put(18,49,'Actual original Wicklow source views, real imported native meshes, no exposure change',16)
for j,tag in enumerate(('clear','active')):
 im=Image.open(p/f'alcove-{tag}.png').convert('RGB');bb=m['alcove']['actual_minmax_image_bbox'];dr=ImageDraw.Draw(im);dr.rectangle((bb[0]-13,bb[1]-13,bb[2]+13,bb[3]+13),outline=(208,206,165),width=2);im.thumbnail((530,320));o.paste(im,(13+j*545,82));put(21+j*545,89,'OFF' if j==0 else 'ON / near camera',17,(255,253,244))
put(16,413,'Stage-matched wider source room view',16)
for j,tag in enumerate(('clear','active')):
 im=Image.open(p/f'doorway-{tag}.png').convert('RGB');bb=m['doorway']['actual_minmax_image_bbox'];dr=ImageDraw.Draw(im);dr.rectangle((bb[0]-13,bb[1]-13,bb[2]+13,bb[3]+13),outline=(208,206,165),width=2);im.thumbnail((530,250));o.paste(im,(13+j*545,441));put(21+j*545,448,'OFF' if j==0 else 'ON / wide camera',15,(255,253,244))
put(16,702,'Enlarged actual source geometry, exact same macro camera',16)
for j,tag in enumerate(('pbr','clay')):
 im=Image.open(p/f'actual-native-flake-macro-{tag}.png').convert('RGB');im.thumbnail((530,250));o.paste(im,(13+j*545,730));put(21+j*545,737,'Mapped original plaster PBR' if j==0 else 'Solid gray clay / no textures',16,(255,253,244))
put(18,995,'The macro deliberately enlarges the 2–3 cm authored shapes. True depth is evident but contour realism remains held.',15)
put(18,1035,'CPU source views only; native runtime visual fidelity, physical illumination and performance are not established.',14)
out=p/'Ashbrook-R1-actual-source-and-clay-review.jpg';o.save(out,quality=91,subsampling=0,optimize=True);assert out.stat().st_size<=350000
q={'scope':'Actual imported native source triangles at real authored cm dimensions. CPU Cycles same macro camera and neutral lighting. Original PBR textures vs solid clay. Rendering uses supported CPU path (installed renderer does not have OpenImageDenoise). Room comparisons are actual original CPU source cameras with actual authored pose replay, not native game visuals.','primary_actual_review_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'actual_macro_pbr_sha256':hashlib.sha256((p/'actual-native-flake-macro-pbr.png').read_bytes()).hexdigest(),'actual_macro_clay_sha256':hashlib.sha256((p/'actual-native-flake-macro-clay.png').read_bytes()).hexdigest(),'actual_source_macro_triangles':78}
(r/'evidence/actual-native-clay-and-pbr-macro.json').write_text(json.dumps(q,indent=2)+'\n')
print(out,out.stat().st_size,q['primary_actual_review_sha256'])
