from pathlib import Path
import hashlib,json,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).resolve().parents[1];q=r.parents[5];p=r/'previews';stock=r.parent.parent/'M-SMOKE-006/r1';f='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';s=ImageFont.truetype(f,14);med=ImageFont.truetype(f,17);title=ImageFont.truetype(f,21)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();aliases={};patches={}
native=json.loads((r/'tests/native-morph-primary.json').read_text());fr=native['actual_native_normalized_blend_weight_frames'];alt=max(range(0,len(fr),2),key=lambda i:fr[i]['actual_blended_world_bounds_max'][2]);altidx=alt//2
for n in ['lower','upper']:
 I=Image.open(p/f'{n}-clear.png').convert('RGB');D=Image.open(p/f'{n}-disabled.png').convert('RGB');A=Image.open(p/f'{n}-active.png').convert('RGB');N=Image.open(p/f'{n}-no-depth-negative.png').convert('RGB');W,H=I.size;assert np.array_equal(np.asarray(I),np.asarray(D))
 z=stock/'previews'/f'{n}-clear.png';assert (p/f'{n}-clear.png').read_bytes()==(p/f'{n}-disabled.png').read_bytes()==z.read_bytes()
 for tag in ['clear','disabled']:aliases[f'previews/{n}-{tag}.png']={'same_bytes_as_retained':str(z.relative_to(q)),'bytes':z.stat().st_size,'sha256':sha(z)}
 a=p/f'{n}-active.png';b=p/f'{n}-no-depth-negative.png';ar=np.asarray(A);nr=np.asarray(N);diff=np.any(ar!=nr,axis=2)
 if a.read_bytes()==b.read_bytes():aliases[f'previews/{n}-no-depth-negative.png']={'same_bytes_as_new_active':str(a.relative_to(r)),'bytes':a.stat().st_size,'sha256':sha(a)}
 elif diff.any():
  yy,xx=np.where(diff);box0=(int(xx.min()),int(yy.min()),int(xx.max()+1),int(yy.max()+1));pp=p/f'{n}-no-depth-pixel-patch.png';N.crop(box0).save(pp);rest=A.copy();rest.paste(Image.open(pp),box0[:2]);assert np.array_equal(np.asarray(rest),nr)
  patches[n]={'scope':'Actual wrong-depth source proof exact decoded RGB lossless reconstruction from canonical active plus unique actual pixel patch, not original duplicate encoded PNG.','active_path':str(a.relative_to(r)),'active_sha256':sha(a),'patch_path':str(pp.relative_to(r)),'patch_sha256':sha(pp),'patch_box_top_origin':list(box0),'actual_wrong_depth_RGB_sha256':hashlib.sha256(nr.tobytes()).hexdigest(),'original_full_negative_png_sha256':sha(b),'actual_exact_reconstructed_decoded_pixels':True,'changed_pixel_count':int(diff.sum())}
 m=json.loads((r/'evidence'/f'{n}-optical.json').read_text());x0,y0,x1,y1=m['actual']['roi_bottom_origin'];box=(max(0,x0-19),max(0,H-y1-19),min(W,x1+19),min(H,H-y0+19));cw,ch=box[2]-box[0],box[3]-box[1];scale=min(2.5,178/ch,250/cw);size=(round(cw*scale),round(ch*scale))
 C=Image.new('RGB',(2*W+24,H+size[1]+144),(22,26,30));g=ImageDraw.Draw(C)
 g.text((9,8),f'Bellmarsh R1 · actual original inert guard snagged cloth · {n}',font=title,fill='white')
 g.text((9,35),'Actual native closed cloth blend data and actual original Marwick source geometry/camera. CPU shape and source optical proof, not native GPU.',font=s,fill=(208,215,219))
 g.text((9,54),'Fixed anchor and gentle local artistic morph only; no actual cloth/wind dynamics, collision or game system.',font=s,fill=(208,215,219))
 for x,img,label in [(8,I,'Exact original clear / disabled'),(W+16,A,'Actual native blended source art')]:
  C.paste(img,(x,76));g.text((x,H+79),label,font=med,fill='white')
 F=Image.open(p/f'{n}-frames'/f'{altidx:03}.png').convert('RGB')
 for i,(im,label) in enumerate([(I,'Exact original source crop'),(A,'Selected actual art crop'),(N if n=='lower' else F,'Wrong depth bypass' if n=='lower' else 'Alternate actual morph sample')]):
  x=12+i*(size[0]+35);C.paste(im.crop(box).resize(size,Image.Resampling.NEAREST),(x,H+109));g.text((x,H+size[1]+111),label,font=s,fill='white')
 g.text((12,H+size[1]+130),'Unamplified actual source pixel crops, nearest-neighbour only. Actual alternate sample uses lower source proof sampling.',font=s,fill='white')
 pi=p/f'Bellmarsh-{n}-actual.jpg';C.save(pi,quality=88,subsampling=1)
 delta=np.max(abs(np.asarray(I,int)-np.asarray(A,int)),2);neg=np.max(abs(np.asarray(N,int)-np.asarray(A,int)),2)
 m['actual_display_delta']={'pixels_gt_1_level':int((delta>1).sum()),'pixels_gt_4_levels':int((delta>4).sum()),'peak_display_delta':int(delta.max()),'actual_wrong_depth_changed_pixels_gt4':int((neg>4).sum()),'primary_preview_sha256':sha(pi),'alternate_actual_native_morph_phase_index':alt}
 (r/'evidence'/f'{n}-optical.json').write_text(json.dumps(m,indent=2)+'\n');print(n,m['actual_display_delta'])
(r/'evidence/optical-exact-aliases.json').write_text(json.dumps({'scope':'Exact rendered off-state and clear original PNG retained prior original source. Unoccluded upper wrong-depth image may exactly alias active.','files':aliases},indent=2)+'\n')
(r/'evidence/actual-wrong-depth-pixel-restores.json').write_text(json.dumps({'scope':'Actual result source negative encoded full near-duplicate PNG replaced by exact decoded RGB restoration against active plus lossless patch. Actual source and patch reconstruction exact.','patches':patches},indent=2)+'\n')
movie=p/'Bellmarsh-actual-source-one-shot.mp4'
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-framerate','165/32','-i',str(p/'lower-frames/%03d.png'),'-framerate','165/32','-i',str(p/'upper-frames/%03d.png'),'-filter_complex','[0:v][1:v]hstack=inputs=2[v]','-map','[v]','-c:v','libx264','-preset','medium','-crf','23','-pix_fmt','yuv420p','-an','-movflags','+faststart',str(movie)],check=True)
raw=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-threads','2','-i',str(movie),'-f','framemd5','-'],capture_output=True,text=True,check=True).stdout;hs=[x.split(',')[-1].strip()for x in raw.splitlines()if x and not x.startswith('#')];assert len(hs)==33
dur=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','default=noprint_wrappers=1:nokey=1',str(movie)],capture_output=True,text=True,check=True).stdout)
(r/'evidence/motion-readback.json').write_text(json.dumps({'actual_decoded_frames':len(hs),'actual_decoded_distinct_frames':len(set(hs)),'actual_container_duration_s':dur,'captured_actual_native_phase_indices':list(range(0,65,2)),'sampled_source_proof_rate_fps':165/32,'sha256':sha(movie),'scope':'Actual sampled normalized native blend shape weight capture and exact stock original source camera replay. Silent sampled evidence, not actual GPU or renderer FPS.'},indent=2)+'\n')
print('actual source sampled decoded motion',len(hs),len(set(hs)),dur,'primary bytes',sum(x.stat().st_size for x in p.glob('Bellmarsh-*.jpg')))
