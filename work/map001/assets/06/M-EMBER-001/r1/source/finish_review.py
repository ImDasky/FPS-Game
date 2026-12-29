from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,json,hashlib,subprocess
r=Path(__file__).resolve().parents[1];p=r/'previews';fp='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';f=ImageFont.truetype(fp,15);title=ImageFont.truetype(fp,20)
for n in ['street','side']:
 I=Image.open(p/(n+'-clear.png')).convert('RGB');J=Image.open(p/(n+'-elmwick.png')).convert('RGB');W,H=I.size
 d=np.max(abs(np.asarray(I,int)-np.asarray(J,int)),2);idx=np.argmax(d);yy,xx=np.unravel_index(idx,d.shape);x0=int(max(0,min(W-170,xx-85)));y0=int(max(0,min(H-170,yy-85)));box=(x0,y0,x0+170,y0+170)
 card=Image.new('RGB',(2*W+24,H+340+128),(17,22,27));dr=ImageDraw.Draw(card);dr.text((12,10),'Elmwick stylized 3D glints | original Wicklow exterior • '+n,font=title,fill='white');dr.text((12,40),'Actual original source frame + actual captured native closed-mesh transforms/color/opacity, CPU optics. No Godot GPU.',font=f,fill=(205,211,219))
 for i,im in enumerate([I,J]):
  x=8+i*(W+8);card.paste(im,(x,70));dr.text((x,H+74),['Original unchanged','Active nonfunctional warm faceted glints / same eye'][i],font=f,fill='white')
  card.paste(im.crop(box).resize((340,340),resample=Image.Resampling.NEAREST),(x,H+96))
 dr.text((8,H+442),'2× matching actual pixel crop around strongest source glint; full-frame visual scale above.',font=f,fill='white')
 path=p/('Elmwick-'+n+'-actual.jpg');card.save(path,quality=93,subsampling=0)
 info=json.loads((r/'evidence'/(n+'-actual-optics.json')).read_text());info['actual_display_delta']={'pixels_gt_1_level':int((d>1).sum()),'pixels_gt_4_levels':int((d>4).sum()),'pixels_gt_10_levels':int((d>10).sum()),'peak_display_delta':int(d.max()),'comparison_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
 (r/'evidence'/(n+'-actual-optics.json')).write_text(json.dumps(info,indent=2)+'\n');print(n,info['actual_display_delta'])
 frames=sorted((p/(n+'-frames')).glob('*.png'));assert len(frames)==120;assert len(set(hashlib.sha256(f.read_bytes()).hexdigest() for f in frames))>=80
movie=p/'Elmwick-two-camera-actual-glint-loop.mp4';subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-threads','2','-y','-framerate','10','-i',str(p/'street-frames/%03d.png'),'-framerate','10','-i',str(p/'side-frames/%03d.png'),'-filter_complex','[0:v][1:v]hstack=inputs=2[v]','-map','[v]','-c:v','libx264','-preset','medium','-crf','14','-pix_fmt','yuv420p','-an','-movflags','+faststart',str(movie)],check=True)
q=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-threads','2','-i',str(movie),'-f','framemd5','-'],text=True,capture_output=True,check=True).stdout
hashes=[s.split(',')[-1].strip() for s in q.splitlines() if s and not s.startswith('#')];assert len(hashes)==120
(r/'evidence/motion-readback.json').write_text(json.dumps({'duration_s':12.,'fps':10,'decoded_frames':len(hashes),'decoded_distinct':len(set(hashes)),'sha256':hashlib.sha256(movie.read_bytes()).hexdigest(),'scope':'Actual CPU optical intersections on exact native animated geometry and true original receiver source pixels. No native GPU/live renderer claim.'},indent=2)+'\n')
print('actual motion',len(hashes),len(set(hashes)))
