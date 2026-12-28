"""Registered optical readback; crops below are actual pixels with no repainting."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,json
P=Path(__file__).resolve().parents[1]/'proof'
old=Image.open(P/'controls/fracture.png').convert('RGB');new=Image.open(P/'calibrated/fracture.png').convert('RGB')
assert old.size==new.size==(720,468)
a,b=map(lambda im:np.asarray(im,dtype=np.int16),[old,new]);diff=b-a
# This polygon follows the lower three-centimetre run of the physically sheared narrow face,
# not the top, the dark floor shadow or the background. Recorded pixel sites belong to this camera only.
from PIL import Image as I
ms=I.new('1',old.size);m=ImageDraw.Draw(ms);m.polygon([(360,289),(390,285),(420,280),(450,276),(480,270),(510,262),(510,269),(480,277),(450,283),(420,287),(390,292),(360,296)],fill=1)
# Also record whole registered frame. No automatic metric is an art score.
roi=np.asarray(ms,dtype=bool)
lum=np.array([.2126,.7152,.0722])
read={'pixel_units':'sRGB display values / 255; matched Cycles camera, samples, exposure and lighting','resolution':[720,468],'samples':64,'near_triangles':9652,'whole_frame_changed_by_more_than_4_rgb_code_values':int((np.abs(diff).max(2)>4).sum()),'whole_frame_total_pixels':int(720*468),'face_roi_pixels':int(roi.sum()),'median_luma_old':float(np.median((a@lum)[roi])),'median_luma_new':float(np.median((b@lum)[roi])),'mean_luma_change_roi':float((diff@lum)[roi].mean()),'outside_check_upper_background_MAE':float(np.abs(diff[10:80,460:680]).mean()),'note':'The selected exposed cross-section is a small part of this 26-cm prop. The rest of the wood intentionally does not change. No artistic rating implied.'}
(P/'paired-readback.json').write_text(json.dumps(read,indent=2)+'\n')
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def f(sz,which=font):return ImageFont.truetype(which,sz)
# Side-by-side reduced full renders, then two generously sized unaltered end-face pixel crops.
canvas=I.new('RGB',(1000,724),(24,26,27));d=ImageDraw.Draw(canvas)
d.text((22,14),'F-WOOD-003  /  AVENWOOD',font=f(25,bold),fill='#eee9dd')
d.text((22,47),'One localized material repair on the same 26 cm offcut',font=f(19),fill='#c7c8c3')
for col,(im,name) in enumerate([(old,'R3  /  longitudinal stock at the break'),(new,'R4  /  photographic cross-grain')]):
 x=22+488*col;d.text((x,91),name,font=f(18,bold),fill='#eedcbb');canvas.paste(im.resize((465,302),I.Resampling.LANCZOS),(x,122))
 crop=im.crop((130,245,538,346)).resize((465,115),I.Resampling.LANCZOS);canvas.paste(crop,(x,465))
d.text((22,437),'Same end-face detail, from the full frames above',font=f(17),fill='#cbc9c0')
d.line((22,598,978,598),fill='#64645c');d.text((22,615),'The grain now follows the cross-section; broad faces, silhouette, and lighting are unchanged.',font=f(17),fill='#ecebe3')
d.text((22,644),'Godot 4.8 native validation; imagery is Blender Cycles CPU of the actual meshes and maps.',font=f(16),fill='#bfc3bc')
d.text((22,673),'Independent art review still pending. No scan claim for the authored roughness or micro-normals.',font=f(15),fill='#bfc3bc')
canvas.save(P/'Avenwood-R4-registered-before-after.jpg',quality=94,subsampling=0,optimize=True); print(json.dumps(read))
