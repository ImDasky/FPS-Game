"""Prepare faithful side-by-side source pixels, and verified 7.5s two-camera loop, with no new imagery."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,hashlib,subprocess
import numpy as np
r=Path(__file__).resolve().parents[1];o=r/'previews'
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
fonts=['/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf']
fontpath=next(p for p in fonts if Path(p).exists())
font=ImageFont.truetype(fontpath,16);small=ImageFont.truetype(fontpath,14);big=ImageFont.truetype(fontpath,22)
for camera in ['court','opposite']:
 receipt=json.loads((r/'evidence'/(camera+'-actual-optics.json')).read_text())
 clear=Image.open(o/(camera+'-clear.png')).convert('RGB');new=Image.open(o/(camera+'-measured.png')).convert('RGB');old=Image.open(o/(camera+'-r1-tone.png')).convert('RGB');bad=Image.open(o/(camera+'-bad-opaque.png')).convert('RGB');W,H=clear.size
 x0,y0,x1,y1=receipt['raster_bbox_bottom_origin'];bbox=(max(0,x0-12),max(0,H-y1-10),min(W,x1+12),min(H,H-y0+10))
 cropw,croph=bbox[2]-bbox[0],bbox[3]-bbox[1]
 card=Image.new('RGB',(W*2+36,H+2*croph+132),(19,23,27));d=ImageDraw.Draw(card)
 d.text((16,12),'Rookwell / R3 recovery — original court / '+camera,fill='white',font=big)
 d.text((16,42),'Exact original Cycles frame • measured source transfer • no native Godot framebuffer',fill=(198,212,217),font=small)
 card.paste(clear,(12,73));card.paste(new,(W+24,73))
 d.text((18,H+76),'Original unchanged',fill='white',font=font);d.text((W+30,H+76),'R3 Recovery — same first-person angle',fill='white',font=font)
 wstep=(card.width-50)//3
 for i,(tag,image) in enumerate([('R1 airlight tone',old),('R3 measured + opaque depth',new),('Wrong: no opaque cutoff',bad)]):
  c=image.crop(bbox);c=c.resize((int(cropw*min(2.,wstep/cropw)),croph*2),resample=Image.Resampling.NEAREST)
  x=12+i*wstep;card.paste(c,(x,H+101));d.text((x,H+104+croph*2),tag,fill='white',font=small)
 card.save(o/('Rookwell-R3-'+camera+'-matched.jpg'),quality=91,subsampling=0)
 m=lambda a,b:np.max(np.abs(np.asarray(a).astype(int)-np.asarray(b).astype(int)),axis=-1)
 diff=m(new,clear);old_diff=m(old,clear);bad_diff=m(bad,new)
 receipt['display_pixel_controls']={'selected_phase':receipt['selected_phase'],'corrected_gt_2_rgb_levels':int((diff>2).sum()),'old_tone_gt_2_rgb_levels':int((old_diff>2).sum()),'max_display_change':int(diff.max()),'bad_opaque_gt_2_levels':int((bad_diff>2).sum()),'crop_is_unamplified_rgb_nearest_neighbor':True}
 receipt['comparison_jpg_sha256']=digest(o/('Rookwell-R3-'+camera+'-matched.jpg'))
 (r/'evidence'/(camera+'-actual-optics.json')).write_text(json.dumps(receipt,indent=2,allow_nan=False)+'\n')
 # Decode every source frame to establish actual changing image sequence.
 frames=sorted((o/(camera+'-motion-temp')).glob('*.png'));assert len(frames)==90
 hist=[digest(p) for p in frames];raw=len(set(hist));assert raw>70
 print(camera,'source frames',len(frames),'distinct',raw,receipt['display_pixel_controls'])
a=o/'court-motion-temp/%03d.png';b=o/'opposite-motion-temp/%03d.png';movie=o/'Rookwell-R3-two-cameras.mp4'
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-framerate','12','-i',str(a),'-framerate','12','-i',str(b),'-filter_complex','[0:v][1:v]hstack=inputs=2[v]','-map','[v]','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p','-an','-movflags','+faststart',str(movie)],check=True)
out=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-threads','2','-i',str(movie),'-f','framemd5','-'],text=True,capture_output=True,check=True).stdout
lines=[l.split(',')[-1].strip() for l in out.splitlines() if l.strip() and not l.startswith('#')]
assert len(lines)==90
(r/'evidence/motion-validation.json').write_text(json.dumps({'file':movie.name,'sha256':digest(movie),'seconds':7.5,'fps':12,'actual_decoded_frames':len(lines),'decoded_distinct_frames':len(set(lines)),'audio':'None. No added audio.','scope':'CPU optical replay on true source geometry + radiance, two synchronized first-person cameras. No generated image; no native GPU/frame-rate claim.'},indent=2)+'\n')
print('movie decoded',len(lines),len(set(lines)),movie.stat().st_size)
