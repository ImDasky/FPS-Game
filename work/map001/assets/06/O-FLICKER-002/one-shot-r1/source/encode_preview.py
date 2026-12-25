"""Lossless inputs to user-viewable, real-time original silent 20-second study; no audio/music track."""
from pathlib import Path
import subprocess,json,hashlib
from PIL import Image,ImageOps,ImageDraw,ImageFont
import numpy as np
r=Path(__file__).resolve().parents[1];e=r/'evidence';p=r/'previews';sh=lambda z:hashlib.sha256(z.read_bytes()).hexdigest()
ref=json.loads((e/'temporal-frames.json').read_text());frames=ref['actual_recorded_anchors'];keys=sorted(frames,key=int);low=min(keys,key=lambda k:frames[k]['source']);base=frames[keys[0]];peak=frames[low];last=frames[keys[-1]];tmp=r/'fixture/frames';clip=p/'ServiceReturn-slow-original-20s.mp4'
subprocess.run(['ffmpeg','-hide_banner','-y','-loglevel','error','-framerate','12','-i',str(tmp/'fr%04d.png'),'-frames:v','240','-an','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(clip)],check=True)
meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(clip)]));assert len(meta['streams'])==1 and meta['streams'][0]['codec_type']=='video' and abs(float(meta['format']['duration'])-20.)<.001 and int(meta['streams'][0]['nb_frames'])==240
out=Image.new('RGB',(962,640),(24,27,30));dr=ImageDraw.Draw(out);font=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n)
dr.text((14,10),'One service-light sag  /  real 18.65-second local envelope',font=font(23),fill='white');dr.text((14,45),'Original wall and shelf geometry, matched Cycles CPU source-light study. Godot tracked the light and diffuser state.',font=font(14),fill='#c4cdc8')
for i,(lab,frame) in enumerate([('Static before the trigger',base),('Weakest source at %.2f s'%peak['t_s'],peak),('After the one-shot: fully static',last)]):
 im=Image.open(r/frame['file']).convert('RGB');x=12+314*i;thumb=ImageOps.contain(im,(308,199),Image.Resampling.LANCZOS);out.paste(thumb,(x,86));dr.text((x,282),lab,font=font(14),fill='white')
# Detail uses the real global image at the same crop in both states; no contrast boost or altered timing.
for i,(lab,f) in enumerate([('Same crop | normal',base),('Same crop | source %.1f%%, lens %.1f%%'%(100*peak['source'],100*peak['opal']),peak)]):
 im=Image.open(r/f['file']).convert('RGB');w,h=im.size;roi=im.crop((round(.14*w),round(.056*h),round(.88*w),round(.565*h)));thumb=ImageOps.contain(roi,(449,252),Image.Resampling.LANCZOS);x=14+i*470;out.paste(thumb,(x,330));dr.text((x,330+thumb.height+9),lab,font=font(15),fill='white')
dr.text((14,608),'No blink, strobe, ambient fade, or repeating loop. The still difference is intentionally small; the attached motion runs at actual timing.',font=font(13),fill='#c4cdc8')
sheet=p/'ServiceReturn-actual-local-response.jpg';out.save(sheet,quality=88,optimize=True)
d={'asset':'O-FLICKER-002','source_index_sha':sh(e/'temporal-frames.json'),'inline_still':{'file':str(sheet.relative_to(r)),'sha256':sh(sheet),'bytes':sheet.stat().st_size},'silent_motion':{'file':str(clip.relative_to(r)),'sha256':sh(clip),'bytes':clip.stat().st_size,'duration_s':float(meta['format']['duration']),'streams':1,'frames':int(meta['streams'][0]['nb_frames']),'dimensions':[meta['streams'][0]['width'],meta['streams'][0]['height']],'frame_rate':meta['streams'][0]['r_frame_rate']},'actual_origin':'Unchanged native fixture/alcove source geometry; Blender CPU AgX basis and actual Godot temporal factors only. Not a claim of target graphics, flicker safety, frame rate, or map integration.'};(e/'visual-handoff.json').write_text(json.dumps(d,indent=2)+'\n');print(sh(e/'visual-handoff.json'),d['inline_still'],d['silent_motion'])
