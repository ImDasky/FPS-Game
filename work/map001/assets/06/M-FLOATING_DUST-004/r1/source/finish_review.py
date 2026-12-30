from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,json,hashlib,subprocess
r=Path(__file__).resolve().parents[1];p=r/'previews'
fp='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';f=ImageFont.truetype(fp,15);title=ImageFont.truetype(fp,20)
for n in ['passage','crosslit']:
 I=Image.open(p/(n+'-clear.png')).convert('RGB');A=Image.open(p/(n+'-ashfield.png')).convert('RGB');W,H=I.size;d=np.max(abs(np.array(I,int)-np.array(A,int)),2)
 y,x=np.unravel_index(np.argmax(d),d.shape);x0=max(0,min(W-150,x-75));y0=max(0,min(H-150,y-75));box=tuple(map(int,(x0,y0,x0+150,y0+150)))
 card=Image.new('RGB',(2*W+24,H+300+128),(17,21,25));dr=ImageDraw.Draw(card);dr.text((12,10),'Ashfield R1 | actual original passage • '+n,font=title,fill='white');dr.text((12,38),'Exact native original room geometry and source texture/light replay. Actual CPU sprite field; no Godot GPU screenshot.',font=f,fill=(205,211,218))
 for i,im in enumerate([I,A]):
  x1=8+i*(W+8);card.paste(im,(x1,70));dr.text((x1,H+74),['Original unchanged','32 registered source motes / same camera'][i],font=f,fill='white')
  card.paste(im.crop(box).resize((300,300),resample=Image.Resampling.NEAREST),(x1,H+96))
 dr.text((8,H+400),'2× unamplified matched-pixel crop around strongest actual mote. Full frame above shows true visual scale.',font=f,fill='white')
 path=p/('Ashfield-'+n+'-actual.jpg');card.save(path,quality=93,subsampling=0)
 j=json.loads((r/'evidence'/(n+'-actual-optics.json')).read_text());j['actual_display_delta']={'affected_pixels_gt_1_level':int((d>1).sum()),'affected_gt_4_levels':int((d>4).sum()),'affected_gt_10_levels':int((d>10).sum()),'peak_difference':int(d.max()),'inspection_crop_top_origin':box,'comparison_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
 (r/'evidence'/(n+'-actual-optics.json')).write_text(json.dumps(j,indent=2)+'\n');print(n,j['actual_display_delta'])
 frames=sorted((p/(n+'-frames')).glob('*.png'));assert len(frames)==120;assert len(set(hashlib.sha256(f.read_bytes()).hexdigest() for f in frames))>=90
movie=p/'Ashfield-two-actual-camera-motion.mp4';subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-framerate','10','-i',str(p/'passage-frames/%03d.png'),'-framerate','10','-i',str(p/'crosslit-frames/%03d.png'),'-filter_complex','[0:v][1:v]hstack=inputs=2[v]','-map','[v]','-c:v','libx264','-preset','medium','-crf','14','-pix_fmt','yuv420p','-an','-movflags','+faststart',str(movie)],check=True)
q=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-threads','2','-i',str(movie),'-f','framemd5','-'],capture_output=True,text=True,check=True).stdout
hashes=[s.split(',')[-1].strip() for s in q.splitlines() if s and not s.startswith('#')];assert len(hashes)==120
(r/'evidence/motion-readback.json').write_text(json.dumps({'duration_s':12.,'fps':10,'decoded_frames':len(hashes),'decoded_distinct_frames':len(set(hashes)),'sha256':hashlib.sha256(movie.read_bytes()).hexdigest(),'scope':'Actual fixed original room source images and subpixel optical replay of actual native world positions. No native GPU.'},indent=2)+'\n');print('actual motion',len(hashes),len(set(hashes)))
