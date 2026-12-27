"""Build a colour-managed source proof and compare two honest alpha methods.
Usage: python source/stabilize_proof.py <provider 7 PNG folder> <dim stable folder> <matched two-strip stable folder> <previews>
No metric here denotes native Godot render output, photometric accuracy or a whole-asset grade."""
import json,hashlib,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import median_filter
old,dim,strip,out=map(Path,sys.argv[1:]);r=out.parent;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
cats={'02-dim-active':dim,'04-left-cover':strip,'06-right-cover':strip}
native=json.loads((r/'evidence/registered-visual-gate.json').read_text());sample={q['view']:q for q in native['source_render_receipt']['images']}
rgb=lambda p:np.asarray(Image.open(p).convert('RGB'));Y=lambda a:a.astype('f8')@[.2126,.7152,.0722]
receipts={};radiance={}
for n,dr in cats.items():
 q=json.loads((dr/(n+'-layer-check.json')).read_text());rows=json.loads((dr/'source-render-verify.json').read_text())['images'];fresh=next(z for z in rows if z['view']==n);orig=sample[n]
 assert {k:v for k,v in orig.items()if k!='sha256'}=={k:v for k,v in fresh.items()if k!='sha256'}; assert q['source_png_sha256']==fresh['sha256']==sha(dr/(n+'.png'));assert orig['sha256']==sha(old/(n+'.png'))
 z=rgb(dr/(n+'.png'));fp=out/(n+'-registered-film.webp');Image.fromarray(z).save(fp,lossless=True,method=6);assert np.array_equal(z,rgb(fp));receipts[n]={**q,'published_lossless_sha256':sha(fp),'render':fresh};radiance[n]=z
crop={'clear dark shoulder':[235,147,266,261],'dark upper field':[175,121,475,137],'right dark field':[475,161,527,225],'wall negative control':[15,118,45,258]}
d={'scope':'Same-wall matched-camera actual source studies. No blur, spatial denoising, native framebuffer or whole-asset grade. Upper/lower are real source Cycles light-transport passes; native sheet coverage is applied in linear light before the source display transform. The RGB WebPs preserve decoded source pixels. Display-neighborhood statistics are a diagnostic, not an image modification. An actual target-device Godot gamma/transparency check remains open.','inputs':receipts,'dim_source_grain':{},'cover_bearing_hilight':{}}
oldL=Y(rgb(old/'02-dim-active.png'));newL=Y(radiance['02-dim-active'])
for name,(x0,y0,x1,y1) in crop.items():
 vals=[]
 for ti in (oldL,newL):
  resid=np.abs(ti-median_filter(ti,3))[y0:y1,x0:x1];vals.append([float(resid.mean()),float(np.percentile(resid,95))])
 d['dim_source_grain'][name]={'xyxy':[x0,y0,x1,y1],'pixels':(x1-x0)*(y1-y0),'stochastic_mean_and_p95':vals[0],'stable_mean_and_p95':vals[1]}
for n,off in [('04-left-cover','05-left-no-cover'),('06-right-cover','07-right-no-cover')]:
 cr=Y(radiance[n])-Y(rgb(old/(off+'.png')));yy,xx=np.mgrid[:cr.shape[0],:cr.shape[1]];inside=(xx>=84)&(xx<=506)&(yy>=121)&(yy<=238);thr=float(np.percentile(cr[inside],90));selected=inside&(cr>=thr);d['cover_bearing_hilight'][n]={'interior_central_rect_xyxy':[84,121,507,239],'reference_removed_original_cover':off,'top_decile_cutoff_display_luma':thr,'selected_pixels':int(selected.sum()),'mean_x':float(xx[selected].mean()),'mean_y':float(yy[selected].mean())}
im=Image.new('RGB',(976,852),'#19242B');draw=ImageDraw.Draw(im)
def t(x,y,s,size=16,b=False):draw.text((x,y),s,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',size),fill='#F1EEE7')
def paste(p,x,y,w,h):
 a=Image.open(p).convert('RGB');a.thumbnail((w,h),Image.Resampling.LANCZOS);im.paste(a,(x,y))
t(19,13,'VARRIS 04   /   STAIR INDEX',26,True);t(19,53,'The same 1.5 mm clear cover, photographed with three source-light settings.',16)
paste(old/'01-service-wall-eye.png',18,94,463,280);paste(dim/'02-dim-active.png',495,94,463,280)
t(18,385,'Installed on the actual service wall • 1.62 m eye',15,True);t(495,385,'Closer, under lower indoor light',15,True)
paste(strip/'04-left-cover.png',18,448,463,280);paste(strip/'06-right-cover.png',495,448,463,280)
t(18,736,'Highlight under the left light',16,True);t(495,736,'Same sign and camera, light moved right',16,True)
t(18,787,'Actual Blender CPU geometry and optics with a registered linear-light clear layer.',15)
t(18,812,'Not a Godot GPU screenshot; target-device comparison is still open.',15)
im.save(out/'Varris-04-real-housing-and-moving-light.webp',quality=92,method=6)
(r/'evidence/stable-film-comparison.json').write_text(json.dumps(d,indent=2)+'\n');print(json.dumps({'grain':d['dim_source_grain'],'light':d['cover_bearing_hilight']},indent=2))
