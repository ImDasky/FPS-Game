from pathlib import Path
import hashlib,json,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).resolve().parents[1];q=r.parents[5];p=r/'previews';old=r.parent/'r1';stock=r.parent.parent/'M-FIRE-001/r1';f='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';s=ImageFont.truetype(f,14);med=ImageFont.truetype(f,17);title=ImageFont.truetype(f,21)
aliases={}
for n in ['interior','street']:
 I=Image.open(p/f'{n}-clear.png').convert('RGB');A=Image.open(p/f'{n}-active.png').convert('RGB');D=Image.open(p/f'{n}-disabled.png').convert('RGB');N=Image.open(p/f'{n}-no-depth-negative.png').convert('RGB');R=Image.open(old/'previews'/f'{n}-active.png').convert('RGB')
 W,H=I.size;assert np.array_equal(np.asarray(I),np.asarray(D));z=stock/'previews'/f'{n}-clear.png';assert (p/f'{n}-clear.png').read_bytes()==(p/f'{n}-disabled.png').read_bytes()==z.read_bytes()
 for k in ['clear','disabled']:aliases[f'previews/{n}-{k}.png']={'same_bytes_as_retained':str(z.relative_to(q)),'bytes':z.stat().st_size,'sha256':hashlib.sha256(z.read_bytes()).hexdigest()}
 a=p/f'{n}-active.png';z=p/f'{n}-no-depth-negative.png'
 if a.read_bytes()==z.read_bytes():aliases[f'previews/{n}-no-depth-negative.png']={'same_bytes_as_new_active':str(a.relative_to(r)),'bytes':a.stat().st_size,'sha256':hashlib.sha256(a.read_bytes()).hexdigest()}
 m=json.loads((r/'evidence'/f'{n}-optical.json').read_text());b=json.loads((old/'evidence'/f'{n}-optical.json').read_text());assert m['selected_native_frame']==b['selected_native_frame']
 B=[m['actual']['roi_bottom_origin'],b['actual']['roi_bottom_origin']];x0=min(z[0]for z in B);y0=min(z[1]for z in B);x1=max(z[2]for z in B);y1=max(z[3]for z in B)
 box=(max(0,x0-18),max(0,H-y1-18),min(W,x1+22),min(H,H-y0+20));cw,ch=box[2]-box[0],box[3]-box[1];scale=min(2.5,218/ch,295/cw);size=(round(cw*scale),round(ch*scale))
 C=Image.new('RGB',(2*W+24,H+size[1]+144),(22,26,30));g=ImageDraw.Draw(C)
 g.text((9,8),f'Ravensill · actual {n} source camera and native pose · R1 → R2',font=title,fill='white')
 g.text((9,35),'Actual native closed ornaments and original Holbeck opaque/glass source. Identical stock camera and native pose, CPU replay not GPU.',font=s,fill=(208,215,219))
 g.text((9,54),'Pure short ornamental glints by original passive hardware. No electrical event/circuit, heat, light source or gameplay.',font=s,fill=(208,215,219))
 for x,img,label in [(8,R,'R1 actual thin art'),(W+16,A,'R2 actual compact art, same pose')]:
  C.paste(img,(x,76));g.text((x,H+79),label,font=med,fill='white')
 for i,(img,label) in enumerate([(I,'Exact clear source crop'),(R,'R1 actual crop'),(A,'R2 actual crop')]):
  x=12+i*(size[0]+40);C.paste(img.crop(box).resize(size,Image.Resampling.NEAREST),(x,H+109));g.text((x,H+size[1]+111),label,font=s,fill='white')
 g.text((12,H+size[1]+130),'Unamplified source pixel crops, nearest-neighbour enlargement only. Same proof supersampling and original source camera.',font=s,fill='white')
 pi=p/f'Ravensill-R2-{n}-actual.jpg';C.save(pi,quality=89,subsampling=1)
 d=np.max(abs(np.asarray(I,int)-np.asarray(A,int)),2);negative=np.max(abs(np.asarray(N,int)-np.asarray(A,int)),2)
 m['actual_display_delta']={'pixels_gt_1_level':int((d>1).sum()),'pixels_gt_4_levels':int((d>4).sum()),'peak_display_delta':int(d.max()),'actual_wrong_depth_changed_pixels_gt_4':int((negative>4).sum()),'primary_preview_sha256':hashlib.sha256(pi.read_bytes()).hexdigest()}
 m['actual_same_pose_R1_comparison']={'previous_actual_visible_samples':b['actual']['actual_visible_samples'],'current_actual_visible_samples':m['actual']['actual_visible_samples'],'previous_actual_display_changed_pixels_gt4':b['actual_display_delta']['pixels_gt_4_levels'],'current_actual_display_changed_pixels_gt4':int((d>4).sum()),'previous_actual_opaque_rejected':b['actual']['actual_opaque_rejected'],'current_actual_opaque_rejected':m['actual']['actual_opaque_rejected'],'same_source_phase_and_proof_supersampling':True}
 (r/'evidence'/f'{n}-optical.json').write_text(json.dumps(m,indent=2)+'\n');print(n,m['actual_display_delta'],m['actual_same_pose_R1_comparison'])
(r/'evidence/optical-exact-aliases.json').write_text(json.dumps({'scope':'Actual clear/disabled byte identical retained original stock. Normal interior no-depth identical if no original foreground opaque hit; unique street negative remains actual source proof.','files':aliases},indent=2)+'\n')
movie=p/'Ravensill-R2-actual-ornamental-one-shot.mp4';subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-framerate','30','-i',str(p/'interior-frames/%03d.png'),'-framerate','30','-i',str(p/'street-frames/%03d.png'),'-filter_complex','[0:v][1:v]hstack=inputs=2[v]','-map','[v]','-c:v','libx264','-preset','medium','-crf','23','-pix_fmt','yuv420p','-an','-movflags','+faststart',str(movie)],check=True)
raw=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-threads','2','-i',str(movie),'-f','framemd5','-'],capture_output=True,text=True,check=True).stdout;hs=[x.split(',')[-1].strip()for x in raw.splitlines()if x and not x.startswith('#')];assert len(hs)==36
(r/'evidence/motion-readback.json').write_text(json.dumps({'actual_decoded_frames':len(hs),'actual_decoded_distinct_frames':len(set(hs)),'duration_s':1.2,'fps':30,'sha256':hashlib.sha256(movie.read_bytes()).hexdigest(),'scope':'Actual native ornamental geometry/pose/alpha and original source optical replay, no native GPU/real electrical process/audio.'},indent=2)+'\n')
print('decoded',len(hs),len(set(hs)),'previews',sum(x.stat().st_size for x in p.glob('Ravensill-R2-*.jpg')))
