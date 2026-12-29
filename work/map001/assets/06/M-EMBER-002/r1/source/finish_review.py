from pathlib import Path
import hashlib,json,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).resolve().parents[1];q=r.parents[5];p=r/'previews';old=r.parent.parent/'M-SMOKE-006/r1';f='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';s=ImageFont.truetype(f,14);med=ImageFont.truetype(f,17);title=ImageFont.truetype(f,20)
aliases={}
for n in ['lower','upper']:
 I=Image.open(p/f'{n}-clear.png').convert('RGB');D=Image.open(p/f'{n}-disabled.png').convert('RGB');A=Image.open(p/f'{n}-active.png').convert('RGB');N=Image.open(p/f'{n}-no-depth-negative.png').convert('RGB');W,H=I.size;assert np.array_equal(np.asarray(I),np.asarray(D))
 z=old/'previews'/f'{n}-clear.png';assert (p/f'{n}-clear.png').read_bytes()==(p/f'{n}-disabled.png').read_bytes()==z.read_bytes()
 for k in ['clear','disabled']:aliases[f'previews/{n}-{k}.png']={'same_bytes_as_retained':str(z.relative_to(q)),'bytes':z.stat().st_size,'sha256':hashlib.sha256(z.read_bytes()).hexdigest()}
 a=p/f'{n}-active.png';z=p/f'{n}-no-depth-negative.png'
 if a.read_bytes()==z.read_bytes():aliases[f'previews/{n}-no-depth-negative.png']={'same_bytes_as_new_active':str(a.relative_to(r)),'bytes':a.stat().st_size,'sha256':hashlib.sha256(a.read_bytes()).hexdigest()}
 m=json.loads((r/'evidence'/f'{n}-optical.json').read_text());x0,y0,x1,y1=m['actual']['roi_bottom_origin'];box=(max(0,x0-15),max(0,H-y1-15),min(W,x1+15),min(H,H-y0+15));cw,ch=box[2]-box[0],box[3]-box[1];scale=min(1.65,180/ch,440/cw);size=(round(cw*scale),round(ch*scale))
 C=Image.new('RGB',(2*W+24,H+size[1]+144),(22,26,30));g=ImageDraw.Draw(C)
 g.text((9,8),f'Corbelmere R1 · actual original stair source · slow warm ornamental flecks · {n}',font=title,fill='white')
 g.text((9,35),'Actual native closed art geometries and original Marwick source camera with true opaque source geometry. CPU proof, not native GPU.',font=s,fill=(208,215,219))
 g.text((9,54),'Purely decorative source art: no fire, heat, light source, ignition, electrical, real material process or gameplay.',font=s,fill=(208,215,219))
 for x,img,label in [(8,I,'Exact clear original / disabled'),(W+16,A,'Actual native-art CPU source replay')]:
  C.paste(img,(x,76));g.text((x,H+79),label,font=med,fill='white')
 for i,(img,label) in enumerate([(I,'Clear original'),(A,'Actual active crop'),(N,'Wrong depth-bypass control')]):
  x=12+i*(size[0]+35);C.paste(img.crop(box).resize(size,Image.Resampling.NEAREST),(x,H+109));g.text((x,H+size[1]+111),label,font=s,fill='white')
 g.text((12,H+size[1]+130),'Unamplified matching source pixels, nearest-neighbour enlargement. Optional original stair is not a complete enclosed/playable room.',font=s,fill='white')
 pi=p/f'Corbelmere-{n}-actual.jpg';C.save(pi,quality=88,subsampling=1)
 d=np.max(abs(np.asarray(I,int)-np.asarray(A,int)),2);wrong=np.max(abs(np.asarray(N,int)-np.asarray(A,int)),2)
 m['actual_display_delta']={'pixels_gt_1_level':int((d>1).sum()),'pixels_gt_4_levels':int((d>4).sum()),'peak_display_delta':int(d.max()),'wrong_depth_bypass_changed_pixels_gt4':int((wrong>4).sum()),'primary_preview_sha256':hashlib.sha256(pi.read_bytes()).hexdigest()}
 (r/'evidence'/f'{n}-optical.json').write_text(json.dumps(m,indent=2)+'\n');print(n,m['actual_display_delta'])
(r/'evidence/optical-exact-aliases.json').write_text(json.dumps({'scope':'Actual newly rendered clear/disabled PNG exact retained original Haverleigh clear. Wrong opaque cutoff source proof remains unique when changed.','files':aliases},indent=2)+'\n')
movie=p/'Corbelmere-actual-source-one-shot.mp4';subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-framerate','40/7','-i',str(p/'lower-frames/%03d.png'),'-framerate','40/7','-i',str(p/'upper-frames/%03d.png'),'-filter_complex','[0:v][1:v]hstack=inputs=2[v]','-map','[v]','-c:v','libx264','-preset','medium','-crf','24','-pix_fmt','yuv420p','-an','-movflags','+faststart',str(movie)],check=True)
raw=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-threads','2','-i',str(movie),'-f','framemd5','-'],capture_output=True,text=True,check=True).stdout;hs=[x.split(',')[-1].strip()for x in raw.splitlines()if x and not x.startswith('#')];assert len(hs)==48
dur=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','default=noprint_wrappers=1:nokey=1',str(movie)],capture_output=True,text=True,check=True).stdout)
(r/'evidence/motion-readback.json').write_text(json.dumps({'actual_decoded_frames':len(hs),'actual_decoded_distinct_frames':len(set(hs)),'actual_container_duration_s':dur,'captured_native_review_sample_rate_fps':40/7,'sha256':hashlib.sha256(movie.read_bytes()).hexdigest(),'scope':'48 exact native sampled world transforms/material states in actual original source camera replay. Visual proof sample video, not native GPU capture/render frame-rate. Silent and purely decorative.'},indent=2)+'\n')
print('decoded motion',len(hs),len(set(hs)),dur,'preview bytes',sum(x.stat().st_size for x in p.glob('Corbelmere-*.jpg')))
