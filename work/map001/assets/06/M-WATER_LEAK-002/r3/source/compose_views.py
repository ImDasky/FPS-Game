"""Restore full metric-camera frame around a truly traced small sphere/cap patch. Never fabricate pixels; normalize neither exposure nor optics."""
from pathlib import Path
import sys, json, hashlib, shutil
import numpy as np
from PIL import Image,ImageDraw,ImageFont
old,out,dest=map(lambda z:Path(z).resolve(),sys.argv[1:4]);dest.mkdir(parents=True,exist_ok=True)
jj=json.loads((out/'lip-render-provenance.json').read_text());records=[]
for q in jj['shots']:
 v=q['name'].split('_')[0]
 if q['name']!=v:continue
 org=Image.open(old/(v+'-wet.png')).convert('RGB');X,Y=org.size
 x0,y0,x1,y1=q['crop_xyxy_bottom_origin'];roi=Image.open(out/q['physical_new_patch']).convert('RGB');xr,yr=roi.size
 if org.size!=tuple(q['full_camera_px']) or abs(xr-(x1-x0))>1 or abs(yr-(y1-y0))>1:raise Exception((org.size,roi.size,q))
 # Align against authentic context using the immobilized border; Blender rounds normalized borders to integers.
 best=None
 for dx in (-1,0,1):
  for dy in (-1,0,1):
   xp=x0+dx;yp=Y-y1+dy;c0=org.crop((xp,yp,xp+xr,yp+yr))
   diff=np.abs(np.array(c0,dtype=int)-np.array(roi,dtype=int));mask=np.ones((yr,xr),bool);mask[5:-5,5:-5]=False
   score=diff[mask].mean()
   if best is None or score<best[0]:best=(score,xp,yp)
 err,xp,yp=best
 merged=org.copy();merged.paste(roi,(xp,yp));full=dest/(v+'-full-player.png');merged.save(full,optimize=True)
 # Enlarged detail is a disclosure, not an independent asset. Use exact integer nearest-neighbor magnification of both.
 before=org.crop((xp,yp,xp+xr,yp+yr));ww=300;pad=34;size=(ww,int(ww*yr/xr))
 page=Image.new('RGB',(size[0]*2+30,size[1]+57),'#131a1d');d=ImageDraw.Draw(page)
 d.text((8,7),'R1: damp substrate only',fill='white');d.text((size[0]+20,7),'R3: transmitted stone through water',fill='white')
 page.paste(before.resize(size,Image.Resampling.NEAREST),(8,25));page.paste(roi.resize(size,Image.Resampling.NEAREST),(size[0]+20,25));d.text((8,size[1]+31),f'{v} camera | identical UVs, illumination and exposure | {xr} x {yr} native image pixels, enlarged',fill='#b1c0c5')
 page.save(dest/(v+'-actual-r1-r3-magnification.png'),optimize=True)
 delta=np.max(abs(np.array(roi,dtype=int)-np.array(before,dtype=int)),axis=2)
 records.append({'view':v,'raw_roi':q['physical_new_patch'],'raw_sha256':hashlib.sha256((out/q['physical_new_patch']).read_bytes()).hexdigest(),'full_source':v+'-wet.png','full_source_sha256':hashlib.sha256((old/(v+'-wet.png')).read_bytes()).hexdigest(),'final_full':full.name,'final_sha256':hashlib.sha256(full.read_bytes()).hexdigest(),'rect_top_origin':[xp,yp,xr,yr],'registered_border_mean_abs_srgb_byte_difference':err,'peak_delta_srgb':int(delta.max()),'pixels_delta_at_least_8_srgb_codes':int((delta>=8).sum()),'status':'CPU traced new lip region on authentic still, not native GPU. Registration valid only if source, camera and ROI match.'})
(dest/'registered-visual-delivery.json').write_text(json.dumps(records,indent=2)+'\n');print(json.dumps(records))
