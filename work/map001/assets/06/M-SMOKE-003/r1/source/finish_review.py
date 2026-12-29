"""Review plates of actual matched RGBs and real-time source loops; no invented image."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import numpy as np,json,hashlib,subprocess
r=Path(__file__).resolve().parents[1];p=r/'previews'
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
big=ImageFont.truetype(font,20);small=ImageFont.truetype(font,14)
for view in ['alcove','doorway']:
 rows=[Image.open(p/(view+'-'+f+'.png')).convert('RGB') for f in ['clear','calver','no-depth-negative']]
 W,H=rows[0].size;d=json.loads((r/'evidence'/(view+'-optical.json')).read_text())
 x0,y0,x1,y1=d['roi_bottom_origin'];box=(max(0,x0-8),max(0,H-y1-8),min(W,x1+8),min(H,H-y0+8))
 # Mark none of the image itself. Actual original pixels are enlarged only for the bottom comparison.
 factor=min(1.3,((W*2-50)//3)/(box[2]-box[0]));cw,ch=int((box[2]-box[0])*factor),int((box[3]-box[1])*factor)
 plate=Image.new('RGB',(2*W+24,H+ch+120),(19,23,27));dr=ImageDraw.Draw(plate);dr.text((10,10),'Calver indoor alcove drift • '+view,fill='white',font=big);dr.text((10,38),'Actual original room geometry and material textures, Cycles CPU source optics. No Godot framebuffer.',fill=(208,214,215),font=small)
 plate.paste(rows[0],(8,64));plate.paste(rows[1],(W+16,64));dr.text((8,66+H),'Original unchanged',font=small,fill='white');dr.text((W+16,66+H),'Same player-height view with Calver',font=small,fill='white')
 for i,im in enumerate(rows):
  tile=im.crop(box).resize((cw,ch),resample=Image.Resampling.NEAREST);x=8+i*(cw+12);plate.paste(tile,(x,H+89));dr.text((x,H+92+ch),['Clear','Active','Wrong no opaque cutoff'][i],font=small,fill='white')
 plate.save(p/('Calver-'+view+'-actual.jpg'),quality=92,subsampling=0)
 diff=lambda a,b:np.max(abs(np.asarray(a,dtype=int)-np.asarray(b,dtype=int)),2)
 delta=diff(rows[0],rows[1]);wrong=diff(rows[1],rows[2])
 d['actual_display_delta']={'pixels_gt_2_levels':int((delta>2).sum()),'pixels_gt_8_levels':int((delta>8).sum()),'max_rgb_change':int(delta.max()),'actual_wrong_occlusion_diff_pixels_gt_2_levels':int((wrong>2).sum())};print(view,d['actual_display_delta'])
 (r/'evidence'/(view+'-optical.json')).write_text(json.dumps(d,indent=2)+'\n')
 frames=sorted((p/(view+'-frames')).glob('*.png'));assert len(frames)==100;assert len(set(hashlib.sha256(f.read_bytes()).hexdigest() for f in frames))>90
movie=p/'Calver-original-room-loop.mp4';subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-framerate','10','-i',str(p/'alcove-frames/%03d.png'),'-framerate','10','-i',str(p/'doorway-frames/%03d.png'),'-filter_complex','[0:v][1:v]hstack=inputs=2[v]','-map','[v]','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p','-an','-movflags','+faststart',str(movie)],check=True)
result=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-threads','2','-i',str(movie),'-f','framemd5','-'],capture_output=True,text=True,check=True).stdout
hashes=[l.split(',')[-1].strip() for l in result.splitlines() if l and not l.startswith('#')];assert len(hashes)==100
(r/'evidence/motion-readback.json').write_text(json.dumps({'frame_count':100,'decoded_distinct_frames':len(set(hashes)),'fps':10,'seconds':10.,'scope':'actual two-camera CPU source optics, not native GPU','sha256':hashlib.sha256(movie.read_bytes()).hexdigest()},indent=2)+'\n');print('motion',len(hashes),len(set(hashes)))
