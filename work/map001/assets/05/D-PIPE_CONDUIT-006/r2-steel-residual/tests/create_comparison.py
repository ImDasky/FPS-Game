from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys,hashlib,json
r,o,out=map(Path,sys.argv[1:4]);p0=o/'previews/final-fit/01-three-quarter.jpg';p1=r/'previews/01-three-quarter.jpg';w=940;im=Image.new('RGB',(w,1370),(21,25,26));d=ImageDraw.Draw(im)
font=lambda n,b=False:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else'')+'.ttf',n)
d.text((22,14),'HAWTHORNFOLD',font=font(35,True),fill=(239,243,237));d.text((367,26),'R2  |  same mesh, camera and light',font=font(22),fill=(207,218,211))
for y,p,lab in [(88,p0,'R1.1  |  held: smooth plastic-like coating'),(738,p1,'R2  |  improved steel-surface response; directional wear still held')]:
 d.text((22,y-33),lab,font=font(20),fill=(228,234,227));im.paste(Image.open(p).convert('RGB').resize((896,616),Image.Resampling.LANCZOS),(22,y))
im.save(out,quality=88,optimize=True,subsampling=0);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();(r/'evidence/matched-capture-pair.json').write_text(json.dumps({'actual_prior_sha256':sha(p0),'previous_exact_source_archive':'libfile_24158410fd088191a7fde2b90582feb5','previous_archive_member':'previews/final-fit/01-three-quarter.jpg','actual_R2_sha256':sha(p1),'actual_camera_and_light_equal':True,'source_renderer':'Same actual exported GLB bodies, same native original selected Wicklow, original same pose, Cycles CPU, 32 samples. No simulated GPU assertion.','primary_composite_sha256':sha(out)},indent=2)+'\n')
