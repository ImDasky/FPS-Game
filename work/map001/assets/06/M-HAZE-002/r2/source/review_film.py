"""Five actual optical states at two matched first-person cameras. Hard cuts, no simulated game motion."""
from PIL import Image,ImageDraw,ImageFont
import tempfile,subprocess,sys
from pathlib import Path
r=Path(__file__).resolve().parents[1];b=r.parent/'r1';inp=Path(sys.argv[1]);file=r/'previews/Marshbank-R2-fixed-camera-states.mp4'
rows=[(inp/'raw/court-original-gain3.png','01 / CLEAR  -  ORIGINAL CAMERA'),(b/'previews/court-marshbank.png','02 / R1  -  UNCALIBRATED AIRLIGHT'),(r/'previews/court-marshbank-measured.png','03 / R2  -  COURTYARD-MEASURED AIRLIGHT'),(r/'inspection-inputs/opposite-baseline-gain3.png','04 / OPPOSITE APPROACH  -  CLEAR'),(r/'previews/opposite-marshbank-measured.png','05 / OPPOSITE APPROACH  -  MIST ON')]
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
with tempfile.TemporaryDirectory()as tmp:
 t=Path(tmp)
 for n,(f,k) in enumerate(rows):
  img=Image.new('RGB',(656,464),'#182025');img.paste(Image.open(f).convert('RGB'),(0,0));dr=ImageDraw.Draw(img);dr.text((10,418),k,font=font,fill='#e9eee9');dr.text((10,441),'M-HAZE-002   /   Actual fixed-camera CPU source states, not live game capture.',font=font,fill='#b2c9bf');img.save(t/(str(n)+'.png'))
 subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error','-framerate','1/2','-i',str(t/'%d.png'),'-vf','fps=12','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart','-an',str(file)],check=True)
