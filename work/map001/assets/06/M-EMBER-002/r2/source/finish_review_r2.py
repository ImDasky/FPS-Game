from pathlib import Path
import hashlib,json,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).resolve().parents[1];q=r.parents[5];p=r/'previews';old=r.parent/'r1';stock=r.parent.parent/'M-SMOKE-006/r1';f='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';s=ImageFont.truetype(f,14);med=ImageFont.truetype(f,17);title=ImageFont.truetype(f,20)
aliases={};patches={}
sha=lambda z:hashlib.sha256(z.read_bytes()).hexdigest()
for n in ['lower','upper']:
 I=Image.open(p/f'{n}-clear.png').convert('RGB');D=Image.open(p/f'{n}-disabled.png').convert('RGB');A=Image.open(p/f'{n}-active.png').convert('RGB');N=Image.open(p/f'{n}-no-depth-negative.png').convert('RGB');R=Image.open(old/'previews'/f'{n}-active.png').convert('RGB')
 W,H=I.size;assert np.array_equal(np.asarray(I),np.asarray(D));z=stock/'previews'/f'{n}-clear.png';assert (p/f'{n}-clear.png').read_bytes()==(p/f'{n}-disabled.png').read_bytes()==z.read_bytes()
 for tag in ['clear','disabled']:aliases[f'previews/{n}-{tag}.png']={'same_bytes_as_retained':str(z.relative_to(q)),'bytes':z.stat().st_size,'sha256':sha(z)}
 a=p/f'{n}-active.png';z=p/f'{n}-no-depth-negative.png';aR=np.asarray(A);nR=np.asarray(N)
 diff=np.any(aR!=nR,axis=2)
 if a.read_bytes()==z.read_bytes():aliases[f'previews/{n}-no-depth-negative.png']={'same_bytes_as_new_active':str(a.relative_to(r)),'bytes':a.stat().st_size,'sha256':sha(a)}
 elif diff.any():
  yy,xx=np.where(diff);patch_box=(int(xx.min()),int(yy.min()),int(xx.max()+1),int(yy.max()+1));target=p/f'{n}-no-depth-pixel-patch.png';N.crop(patch_box).save(target)
  check=A.copy();check.paste(Image.open(target),patch_box[:2]);assert np.array_equal(np.asarray(check),nR)
  patches[n]={'scope':'Lossless exact decoded RGB pixel reconstruction of actual wrong-depth source camera output from new canonical active PNG and actual difference PNG patch. Original raw full encoded negative PNG not duplicated; its original SHA is recorded but reconstructed PNG encoding need not be byte-identical.','canonical_active_path':str(a.relative_to(r)),'canonical_active_sha256':sha(a),'actual_wrong_depth_patch_path':str(target.relative_to(r)),'actual_patch_sha256':sha(target),'decoded_RGB_patch_box_top_origin':list(patch_box),'actual_original_wrong_depth_decoded_RGB_sha256':hashlib.sha256(nR.tobytes()).hexdigest(),'original_full_negative_png_sha256':sha(z),'original_full_negative_png_bytes':z.stat().st_size,'actual_exact_reconstructed_pixels':True,'changed_pixel_count':int(diff.sum())}
 else:patches[n]={'scope':'Actual RGB exactly equal canonical active; no separate full encoding stored.','decoded_RGB_sha256':hashlib.sha256(nR.tobytes()).hexdigest()}
 m=json.loads((r/'evidence'/f'{n}-optical.json').read_text());b=json.loads((old/'evidence'/f'{n}-optical.json').read_text());assert m['selected_native_frame']==b['selected_native_frame']
 B=[m['actual']['roi_bottom_origin'],b['actual']['roi_bottom_origin']];x0=min(z[0]for z in B);y0=min(z[1]for z in B);x1=max(z[2]for z in B);y1=max(z[3]for z in B);box=(max(0,x0-16),max(0,H-y1-16),min(W,x1+16),min(H,H-y0+16));cw,ch=box[2]-box[0],box[3]-box[1];scale=min(1.6,182/ch,440/cw);size=(round(cw*scale),round(ch*scale))
 C=Image.new('RGB',(2*W+24,H+size[1]+144),(22,26,30));g=ImageDraw.Draw(C)
 g.text((9,8),f'Corbelmere · actual original {n} stair source camera and native time · R1 → R2',font=title,fill='white')
 g.text((9,35),'Original actual Marwick source, native closed fleck geometry, UV-softened art tint and exact source opaque geometry. CPU proof, not GPU.',font=s,fill=(208,215,219))
 g.text((9,54),'Pure decorative revised staggered paths at exact same review time; no fire, heat, light source, ignition or gameplay.',font=s,fill=(208,215,219))
 for x,im,label in [(8,R,'R1 actual horizontal warm flecks'),(W+16,A,'R2 actual staggered muted flecks')]:
  C.paste(im,(x,76));g.text((x,H+79),label,font=med,fill='white')
 for i,(im,label) in enumerate([(I,'Exact clear original source'),(R,'R1 matched source crop'),(A,'R2 matched source crop')]):
  x=12+i*(size[0]+35);C.paste(im.crop(box).resize(size,Image.Resampling.NEAREST),(x,H+109));g.text((x,H+size[1]+111),label,font=s,fill='white')
 g.text((12,H+size[1]+130),'Unamplified matching original camera pixels, nearest-neighbour enlargement. Optional stair fixture not complete room/gameplay.',font=s,fill='white')
 pi=p/f'Corbelmere-R2-{n}-actual.jpg';C.save(pi,quality=88,subsampling=1)
 delta=np.max(abs(np.asarray(I,int)-np.asarray(A,int)),2);neg=np.max(abs(np.asarray(N,int)-np.asarray(A,int)),2)
 m['actual_display_delta']={'pixels_gt_1_level':int((delta>1).sum()),'pixels_gt_4_levels':int((delta>4).sum()),'peak_display_delta':int(delta.max()),'wrong_depth_bypass_changed_pixels_gt4':int((neg>4).sum()),'primary_preview_sha256':sha(pi)}
 def spread(j):
  a=[(x['roi_bottom_origin'][1]+x['roi_bottom_origin'][3])/2 for x in j['actual']['pieces'] if x['visible_samples']>0];return {'visible_piece_count':len(a),'actual_projected_visible_piece_vertical_center_span_px':float(np.ptp(a)),'actual_projected_visible_piece_vertical_center_std_px':float(np.std(a))}
 m['actual_matched_R1_comparison']={'R1':spread(b),'R2':spread(m),'R1_display_peak':b['actual_display_delta']['peak_display_delta'],'R2_display_peak':int(delta.max()),'same_exact_stock_camera_and_native_phase':True}
 (r/'evidence'/f'{n}-optical.json').write_text(json.dumps(m,indent=2)+'\n');print(n,m['actual_display_delta'],m['actual_matched_R1_comparison'])
(r/'evidence/optical-exact-aliases.json').write_text(json.dumps({'scope':'Actual re-rendered stock clear/disabled exact prior original source bytes. Wrong-depth identical camera encoding aliases active if exact; other wrong-depth unique pixel patches verify exact RGB.', 'files':aliases},indent=2)+'\n')
(r/'evidence/actual-wrong-depth-pixel-restores.json').write_text(json.dumps({'scope':'Original source wrong-depth negative pixel proof deduplicated against canonical active screenshots without losing any decoded RGB pixels. Encoded full negative PNG not stored when patch sufficient; SHA and exact pixel reconstruction separately recorded.','patches':patches},indent=2)+'\n')
movie=p/'Corbelmere-R2-actual-source-one-shot.mp4';subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-framerate','40/7','-i',str(p/'lower-frames/%03d.png'),'-framerate','40/7','-i',str(p/'upper-frames/%03d.png'),'-filter_complex','[0:v][1:v]hstack=inputs=2[v]','-map','[v]','-c:v','libx264','-preset','medium','-crf','24','-pix_fmt','yuv420p','-an','-movflags','+faststart',str(movie)],check=True)
raw=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-threads','2','-i',str(movie),'-f','framemd5','-'],capture_output=True,text=True,check=True).stdout;hs=[x.split(',')[-1].strip()for x in raw.splitlines()if x and not x.startswith('#')];assert len(hs)==48
dur=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','default=noprint_wrappers=1:nokey=1',str(movie)],capture_output=True,text=True,check=True).stdout)
(r/'evidence/motion-readback.json').write_text(json.dumps({'actual_decoded_frames':len(hs),'actual_decoded_distinct_frames':len(set(hs)),'actual_container_duration_s':dur,'captured_native_review_sample_rate_fps':40/7,'sha256':sha(movie),'scope':'48 actual native phase captures, actual source camera replay. CPU source visual evidence, not GPU recording or render FPS. No audio/fire mechanism.'},indent=2)+'\n')
print('decoded motion',len(hs),len(set(hs)),dur,'primary bytes',sum(x.stat().st_size for x in p.glob('Corbelmere-R2-*.jpg')))
