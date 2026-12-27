"""Verify exact source views and true opaque-hit registered negative control, preserving source pixels."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont
src,out=map(Path,sys.argv[1:]);r=out.parent;out.mkdir(parents=True,exist_ok=True);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();meta=json.loads((src/'actual-source-proof.json').read_text())
assert sha(r/'production/bounded_court_haze.gdshader')==meta['native_production_shader_sha256'];assert set(meta['captures'])=={'approach','opposite'}
openRGB=lambda p:np.asarray(Image.open(p).convert('RGB'));data={};measure={};center=np.array(meta['center_xyz_m']);radii=np.asarray(meta['dimensions'])/2;lum=np.array([.2126,.7152,.0722])
for key,cap in meta['captures'].items():
 for rec in cap['images']:
  f=src/(rec['name']+'.png');assert sha(f)==rec['sha256'];a=openRGB(f);dest=out/(rec['name']+'.webp');Image.fromarray(a).save(dest,lossless=True,method=6);assert np.array_equal(a,openRGB(dest));rec['decoded_pixel_preserving_webp_sha256']=sha(dest);data[rec['name']]=a
 # These arrays are genuine calibrated transform inputs saved by Blender; not uploaded to Git.
 g=src/(key+'-private-hits.npz');z=np.load(g);a=np.flipud(z['alpha']);without=np.flipud(z['without_occlusion']);ray=np.flipud(z['ray']);real_depth=np.flipud(z['depth'])
 q=(np.array(cap['eye'])-center)/radii;v=ray/radii;A=np.sum(v*v,axis=-1);mid=-np.sum(q*v,axis=-1)/A;R2=1.-np.sum((q+mid[...,None]*v)**2,axis=-1);wid=np.sqrt(np.maximum(R2,0.)/A);entry=np.maximum(mid-wid,0.)
 occluded=(R2>0.)&(real_depth<=entry)&(without>.015)
 off=data[key+'-off'];good=data[key+'-actual-local-air'];wrong=data[key+'-wrong-ignoring-opaque-depth'];D=np.max(np.abs(good.astype('int16')-off.astype('int16')),axis=-1);E=np.abs((wrong.astype('f8')-off.astype('f8'))@lum)
 assert np.max(a[occluded],initial=0)==0.;assert np.max(D[occluded],initial=0)==0
 measure[key]={'source_private_true_ray_array_sha256':sha(g),'all_zero_transport_pixels':int((a==0).sum()),'zero_transport_changed_RGB_pixels':int(np.count_nonzero((a==0)&(D>0))),'source_physically_before_local_air_and_wrong_unclipped_alpha_gt1_5_percent':int(occluded.sum()),'these_pixels_unchanged_after_correct_depth':int((occluded&(D==0)).sum()),'same_pixels_visible_luma_change_in_bad_control_ge1':int((occluded&(E>=1.)).sum()),'corrected_far_max_percent':float(cap['far_max_alpha'] or 0.)*100.,'corrected_far_mean_percent':float(cap['far_mean_alpha']or 0.)*100.,'maximum_actual_masked_scene_alpha_percent':float(a.max())*100.}
 assert measure[key]['zero_transport_changed_RGB_pixels']==0
 if np.any(occluded):
  ys,xs=np.nonzero(occluded&(E>=1.))
  if len(xs)>0:measure[key]['wrong_control_affected_bbox_xyxy']=[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)]
assert sum(v['source_physically_before_local_air_and_wrong_unclipped_alpha_gt1_5_percent'] for v in measure.values())>800,'no sufficiently informative real near occluder; do not publish an ambiguous control'
P=Image.new('RGB',(1110,1010),'#1A252B');d=ImageDraw.Draw(P)
def t(x,y,s,n=15,b=False):d.text((x,y),s,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else'')+'.ttf',n),fill='#EEEDE6')
def place(name,x,y,size=(530,318),crop=None):
 a=Image.fromarray(data[name])
 if crop:
  a=a.crop(crop);a=a.resize((a.width*2,a.height*2),Image.Resampling.NEAREST);a.thumbnail(size,Image.Resampling.LANCZOS)
  P.paste(a,(x+(size[0]-a.width)//2,y));return
 a.thumbnail(size,Image.Resampling.LANCZOS);P.paste(a,(x,y))
t(18,10,'BRACKEN COURT AIR   /   LOCAL DAYLIGHT HAZE',26,True)
t(18,46,'Actual original receiver geometry. Same source camera, selective depth attenuation only.',17)
row_start=(92,461)
for i,name in enumerate(['approach','opposite']):
 y=row_start[i];place(name+'-off',18,y);place(name+'-actual-local-air',563,y);t(18,y+326,('Approach' if i==0 else 'Second angle')+'  •  no local air',17,True);t(563,y+326,('Approach'if i==0 else 'Second angle')+'  •  bounded local air',17,True)
t(18,851,'Opaque-depth behavior: real near objects remain identical; no global Environment is changed.',17,True)
c=measure['approach'];f=measure['opposite'];t(18,883,f"First view: {c['these_pixels_unchanged_after_correct_depth']:,} demonstrated foreground pixels stay unchanged when the volume is blocked.",15)
t(18,911,f"Maximum corrected far transport: {c['corrected_far_max_percent']:.1f}% / {f['corrected_far_max_percent']:.1f}% in the two actual-source views.",15)
t(18,956,'Blender CPU and source-depth math only — not Godot game pixels, balance evidence, or target-device proof.',15)
P.save(out/'Bracken-Court-actual-depth-pair.webp',quality=91,method=6)
key=max(measure,key=lambda s:measure[s]['same_pixels_visible_luma_change_in_bad_control_ge1']);bounds=measure[key]['wrong_control_affected_bbox_xyxy'];x0,y0,x1,y1=bounds
# Full-registered no-fog/actual/wrong control shows the near physical partition. Crop is an original pixel window.
P=Image.new('RGB',(1110,820),'#1A252B');d=ImageDraw.Draw(P);t(18,12,'FRONT OF THE AIR  /  REAL OPAQUE RECEIVER',26,True);t(18,52,'Same camera and unchanged actual source geometry. Only the mathematical depth ceiling changes.',16)
place(key+'-actual-local-air',18,89,(530,318));place(key+'-wrong-ignoring-opaque-depth',563,89,(530,318));t(18,419,'Actual first-hit limit, local profile',16,True);t(563,419,'Wrong: depth limit deliberately removed',16,True)
crop=[max(0,x0-12),max(0,y0-12),min(data[key+'-off'].shape[1],x1+12),min(data[key+'-off'].shape[0],y1+12)]
place(key+'-actual-local-air',18,470,(525,265),crop);place(key+'-wrong-ignoring-opaque-depth',563,470,(525,265),crop);t(18,743,f"Genuine matched 2× crops; {measure[key]['same_pixels_visible_luma_change_in_bad_control_ge1']:,} of the blocked pixels change by ≥1 luma in the wrong view.",15)
t(18,780,'Every physically blocked test pixel stays exact in the correct view. Native display/transparent sorting remain open.',15)
P.save(out/'Bracken-Court-opaque-depth-control.webp',quality=92,method=6)
receipt={'asset':meta['asset'],'source_receipt':meta,'render_registered_checks':measure,'boards':{n:sha(out/n)for n in ('Bracken-Court-actual-depth-pair.webp','Bracken-Court-opaque-depth-control.webp')},'scope':'These outputs preserve decoded original pixels in six lossless WebPs and compare actual source geometry with the registered smooth optical profile. The deliberate missing-depth case is a negative. No visual modification of actual game framebuffer, native depth pixel capture, layout quality approval or GPU performance is inferred.'}
(r/'evidence/source-visual-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(measure,indent=2))
