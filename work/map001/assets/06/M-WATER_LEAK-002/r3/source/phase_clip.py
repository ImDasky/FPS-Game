"""Encode five genuinely traced, correctly timed sparse states. No artificial interpolation, glints, camera animation, or hanging drop."""
from pathlib import Path
import json,sys,subprocess,shutil,tempfile
from PIL import Image,ImageDraw
r=Path(__file__).resolve().parents[1];raw=Path(sys.argv[1]).resolve();d=r/'previews';j=json.loads((d/'lip-render-provenance.json').read_text());shots=sorted([z for z in j['shots']if z['name'].startswith('grazing')],key=lambda z:z['phase'])
assert len(shots)==5 and [round(z['phase'],2) for z in shots]==[.48,.58,.68,.76,.83];base=Image.open(raw/'grazing-wet.png').convert('RGB')
# Use one fixed rectangle in the real grazing view. Only real re-rendered source pixels are used at each phase.
ax=[s['crop_xyxy_bottom_origin']for s in shots];x0=min(a[0] for a in ax);x1=max(a[2] for a in ax);y0=min(a[1] for a in ax);y1=max(a[3] for a in ax);H=base.height
with tempfile.TemporaryDirectory() as t:
 t=Path(t);arr=[];c=0
 for i,z in enumerate(shots):
  a,b,c0,d0=z['crop_xyxy_bottom_origin'];roi=Image.open(d/z['physical_new_patch']).convert('RGB');ch=base.crop((x0,H-y1,x1,H-y0));ch.paste(roi,(a-x0,y1-d0));frame=Image.new('RGB',(448,352),'#151d20');draw=ImageDraw.Draw(frame)
  draw.text((12,10),'RILLWELL / REAL CAPTURED PHASES',fill='#f4f1e8');draw.text((12,29),'Closed lens. Same camera, same original wet stone.',fill='#a6babd')
  w,h=ch.size;img=ch.resize((w*4,h*4),Image.Resampling.NEAREST);frame.paste(img,((448-img.width)//2,60));draw.text((14,292),f'Cycle: {8.4*z["phase"]:.2f} s    |    Lens fill: {100*z["fill_fraction"]:.0f}%',fill='white');draw.text((14,315),'Cycles CPU source. 5 sampled states; no interpolated motion.',fill='#a6babd');frame.save(t/f'{i:02}.png')
  dur=8.4*(shots[i+1]['phase']-z['phase']) if i+1<len(shots) else .42
  count=round((c+dur)*25)-round(c*25);c+=dur;arr.extend([i]*count)
 cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','448x352','-r','25','-i','pipe:0','-an','-c:v','libx264','-threads','1','-preset','veryfast','-crf','13','-pix_fmt','yuv420p','-movflags','+faststart',str(d/'sampled-fill-release.mp4')]
 p=subprocess.Popen(cmd,stdin=subprocess.PIPE);bytes0={i:Image.open(t/f'{i:02}.png').convert('RGB').tobytes()for i in range(5)}
 for i in arr:p.stdin.write(bytes0[i])
 p.stdin.close();assert p.wait()==0
 out={'source_distinct_poses':5,'encoded_frames':len(arr),'fps':25,'source_godot_cycle_seconds':8.4,'source_phases':[z['phase']for z in shots],'method':'A fixed microscope window into five separately rendered Cycles CPU source moments, held for the actual elapsed time, not a smooth Godot recording; final frame held 0.42 s.','audio':False}
 chk=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-count_frames','-show_entries','stream=width,height,nb_read_frames,duration','-of','json',str(d/'sampled-fill-release.mp4')],text=True);out['encoded_readback']=json.loads(chk)['streams'][0];assert int(out['encoded_readback']['nb_read_frames'])==len(arr);(d/'sampled-clip.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
