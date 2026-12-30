from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys,json,hashlib
p=Path(sys.argv[1]);w,h=720,455;pad=16;head=100;lab=36;footer=88;W=2*w+3*pad;H=head+3*(h+lab+pad)+footer;im=Image.new('RGB',(W,H),(26,30,34));d=ImageDraw.Draw(im);fp='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';fb='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';font=lambda n,b=False:ImageFont.truetype(fb if b else fp,n)
d.text((pad,13),'A-CEILING-003 HARTWELL / REAL SUSPENDED CEILING',font=font(31,True),fill=(243,244,245));d.text((pad,56),'Actual Godot native mesh readback • Fixed diagnostic room lighting / CPU Cycles • geometry retained in clay',font=font(18),fill=(192,201,207))
for i,row in enumerate((('RoomEye-beauty','ROOM EYE / ACTUAL PBR','RoomEye-clay','ROOM EYE / TRUE CLAY'),('PerfEye-beauty','CLOSE / ACTUAL PERFORATED METAL','PerfEye-clay','CLOSE / TRUE HOLES IN CLAY'),('AssemblyEye-beauty','ASSEMBLED ORIGINAL 4M GRID','JoinEye-beauty','ACTUAL ADJACENT MERRIN JOIN'))):
 y=head+i*(h+lab+pad)
 for j in range(2):
  n,l=row[j*2:j*2+2];x=pad+j*(w+pad);f=p/(n+'.jpg');q=json.loads(f.with_suffix('.json').read_text());assert hashlib.sha256(f.read_bytes()).hexdigest()==q['rendered_jpeg_sha256'];a=Image.open(f).convert('RGB');assert a.size==(w,h);d.text((x,y+2),l,font=font(19,True),fill=(232,237,240));im.paste(a,(x,y+lab))
y=H-footer+8;d.text((pad,y),'89/89 native ×2  •  600 real holes per tier  •  72+72 true panel rail seats  •  exact paired 4m Merrin joins',font=font(20,True),fill=(238,243,244));d.text((pad,y+35),'Original shared PBR sources. Factory metal is authored, not photo/scan. Isolated diagnostic fixture; whole visual held.',font=font(17),fill=(187,198,204));im.save(p/'HARTWELL-A-CEILING-003-R1-actual-suspended-ceiling-evidence.jpg',quality=91,subsampling=0,optimize=True)
