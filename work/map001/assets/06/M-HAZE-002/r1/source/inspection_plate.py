"""Make a matched evidence plate directly from actual optical outputs; never substitute concept visuals."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,json,sys,hashlib
r=Path(__file__).resolve().parents[1];p=r/'previews';a=Path(sys.argv[1]);stats={}
for k in ['court','cross','sill']:
 ref=Image.open(a/'raw'/(k+'-original-gain3.png')).convert('RGB')
 off=Image.open(p/(k+'-clear.png')).convert('RGB');on=Image.open(p/(k+'-marshbank.png')).convert('RGB')
 ro=np.asarray(ref,dtype=np.int16);b=np.asarray(off,dtype=np.int16);c=np.asarray(on,dtype=np.int16)
 assert np.array_equal(ro,b),(k,'base must reproduce every published RGB sample')
 d=abs(c-b);stats[k]={'original_and_off_RGB_identical':True,'same_camera_rgb_max_uint8_difference':int(d.max()),'same_camera_rgb_mean_absolute_uint8_difference':float(d.mean()),'changed_pixels_uint8_difference_above_2':int((d.max(-1)>2).sum())}
j=Image.new('RGB',(684,991),'#192025');dr=ImageDraw.Draw(j)
F='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';B='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def txt(x,y,s,z=17,col='#eceeea',bold=False):dr.text((x,y),s,font=ImageFont.truetype(B if bold else F,z),fill=col)
txt(14,11,'MARSHBANK  /  COURTYARD AIR',24,bold=True)
txt(15,47,'M-HAZE-002 R1     •     Overcourt, fixed 1.62 m eye',17,'#aecac8')
for n,k,label in [(0,'court-clear.png','01   CLEAR  /  ORIGINAL OVERCAST EXPOSURE'),(1,'court-marshbank.png','02   COLD POOL  /  SAME EXPOSURE AND VIEW')]:
 top=83+453*n;txt(15,top,label,15,'#dce7dd',True);j.paste(Image.open(p/k).convert('RGB'),(14,top+27))
txt(15,964,'Actual CPU optical comparison on original scene geometry. Not the Godot viewport.',14,'#adc0bd')
j.save(p/'Marshbank-R1-matched-courtyard.jpg',quality=91,optimize=True,subsampling=0)
(r/'evidence/unchanged-clear-controls.json').write_text(json.dumps(stats,indent=2)+'\n')
# Optional eight-second hard-cut comparison of real individual frames, no fake movement.
import tempfile,subprocess
with tempfile.TemporaryDirectory() as td:
 t=Path(td)
 for n,k in enumerate(['court-clear.png','court-marshbank.png']*2):
  frame=Image.open(p/k).convert('RGB');canvas=Image.new('RGB',(656,452),'#192025');canvas.paste(frame,(0,0));dd=ImageDraw.Draw(canvas);dd.text((10,423),('CLEAR' if n%2==0 else 'MARSHBANK ON')+'   /   Same source camera and exposure   •   CPU optical replay',font=ImageFont.truetype(F,15),fill='#ecede5');canvas.save(t/(str(n)+'.png'))
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-framerate','1/2','-i',str(t/'%d.png'),'-vf','fps=12','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart','-an',str(p/'Marshbank-R1-source-toggle.mp4')],check=True)
