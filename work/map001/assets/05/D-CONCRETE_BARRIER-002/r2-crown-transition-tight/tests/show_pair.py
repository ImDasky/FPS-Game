from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys,json,hashlib
r,o,out=map(Path,sys.argv[1:4]);im=Image.new('RGB',(980,818),(23,26,27));d=ImageDraw.Draw(im);font=lambda sz,b=False:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else'')+'.ttf',sz)
d.text((20,15),'BRACKENDALE',font=font(35,True),fill=(237,239,231));d.text((356,26),'R2 shoulder geometry experiment | REJECTED',font=font(20),fill=(228,194,159))
files=[]
for x,y,root,f,lab in [(20,88,o,'01-actual-three-quarter.jpg','R1 actual PBR'),(510,88,r,'01-actual-three-quarter.jpg','R2 actual PBR'),(20,458,o,'02-matched-true-gray.jpg','R1 actual clay'),(510,458,r,'02-matched-true-gray.jpg','R2 clay – visible continuous fissure')]:
 p=root/'previews'/f;files.append({'variant':'R1'if root==o else'R2','name':f,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()});d.text((x,y-27),lab,font=font(17),fill=(227,230,224));im.paste(Image.open(p).convert('RGB').resize((450,304),Image.Resampling.LANCZOS),(x,y))
d.text((20,774),'Same actual stock, illumination and camera; real R2 mesh altered, material unchanged.',font=font(16),fill=(204,209,201));d.text((20,795),'Visible new seam replaces old pits; measured curvature worsened, so R2 is not preferred.',font=font(15),fill=(231,198,160));im.save(out,quality=88,optimize=True,subsampling=0);(r/'evidence/matched-pair-hashes.json').write_text(json.dumps({'prior_source_and_views_exact_reference':'source/prior-pins.json','actual_source_frame_bodies':files,'same_camera_and_material':True,'art_decision':'REJECTED revision candidate, original R1 held'},indent=2)+'\n')
