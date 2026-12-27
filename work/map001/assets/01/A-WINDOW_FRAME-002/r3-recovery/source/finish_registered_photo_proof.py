"""Proof packaging only: crops from actual registered Blender CPU outputs; no painted-in joints.
Full image digests and cameras recorded by render_source.py, and separately player-height photo already retained."""
from pathlib import Path
import numpy as np,hashlib,json,sys
from PIL import Image,ImageDraw,ImageFont
r=Path(sys.argv[1]);p=r/'previews'
fnt='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';font=lambda size:ImageFont.truetype(fnt,size)
pa=['registered-terminal','intentionally-short-terminal'];im=[Image.open(p/(n+'.png')).convert('RGB') for n in pa];meta=[json.loads((p/(n+'.json')).read_text()) for n in pa]
for i,n in enumerate(pa):assert hashlib.sha256((p/(n+'.png')).read_bytes()).hexdigest()==meta[i]['image_sha256']
assert meta[0]['camera_xyz_blender']==meta[1]['camera_xyz_blender'] and meta[0]['cabinet_original_pivot_m']==meta[1]['cabinet_original_pivot_m'] and meta[0]['samples']==meta[1]['samples']==64
rect=(337,171,504,334);out=Image.new('RGB',(960,662),(24,27,31));d=ImageDraw.Draw(out)
titles=['R3: full coped transom meets jamb','Control: same transom shortened by 2%']
for i,(source,title) in enumerate(zip(im,titles)):
 view=source.resize((480,326),Image.Resampling.LANCZOS);out.paste(view,(480*i,36));crop=source.crop(rect);crop.thumbnail((282,250));crop=crop.resize((243,237),Image.Resampling.LANCZOS);out.paste(crop,(480*i+118,389));d.text((480*i+14,10),title,font=font(16),fill='white');d.text((480*i+14,367),'Same crop from the frame above',font=font(13),fill=(209,215,219))
d.text((14,635),'Souter / A-WINDOW_FRAME-002  |  actual native-source meshes in Blender CPU  |  no native-GPU claim',font=font(15),fill=(213,219,220));out.save(p/'Souter-coped-terminal-control.webp',quality=90,method=6)
inspection=Image.new('RGB',(990,398),(24,27,31));dd=ImageDraw.Draw(inspection)
for i,(n,caption) in enumerate([('grazing','Actual raking view'),('neutral','Neutral image-based material'),('wire','Source-mesh topology')]):
 q=Image.open(p/(n+'.png')).convert('RGB');q.thumbnail((330,329));inspection.paste(q,(i*330,34));dd.text((i*330+7,8),caption,font=font(15),fill='white')
dd.text((12,322),'Actual physically modeled four-part Souter surround, not Godot-rendered pixels.',font=font(17),fill=(212,219,225));dd.text((12,355),'Wire shading shows true mesh edges; opaque window glass was not added to the frame.',font=font(16),fill=(185,194,201));inspection.save(p/'Souter-neutral-grazing-and-wire.webp',quality=87,method=6)
aa,bb=[np.asarray(v,dtype='f') for v in im];d=np.abs(aa-bb).mean(2);w0,h0,w1,h1=rect
j={'asset':'A-WINDOW_FRAME-002 scoped final photographic record','native_geometry':'see independent_actual_fit.py and registered-fit.json for true 1561/1526 registered sites per tip. Images prove visual appearance only.','renderer':'Blender 4.3 Cycles CPU, 64 samples; real registered original materials and receiving original cabinet, not native GPU','native_pixel_dimensions':list(im[0].size),'matched_camera_xyz_blender':meta[0]['camera_xyz_blender'],'source_mode_controls':pa,'original_png_SHA256':{n:m['image_sha256'] for n,m in zip(pa,meta)},'registered_detailed_crop_pixel_coordinates':list(rect),'full_frame_absmean_sRGB_difference_over_12':int((d>12).sum()),'unpainted_crop_absmean_sRGB_difference_over_12':int((d[h0:h1,w0:w1]>12).sum()),'note':'Physical 0.98 X scale about centre in the negative alone. Not a new production variant, score or integrated slot.'}
(r/'checks/photographic-terminal-control.json').write_text(json.dumps(j,indent=2)+'\n')
