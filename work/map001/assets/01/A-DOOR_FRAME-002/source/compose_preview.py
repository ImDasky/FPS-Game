"""Format actual Godot-native mesh / Cycles companion photographs into a small in-chat plate, without inventing an image."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys
p=Path(sys.argv[1]);S=Image.new('RGB',(840,828),(28,32,32));draw=ImageDraw.Draw(S)
def font(n):
 try:return ImageFont.truetype('DejaVuSans.ttf',n)
 except OSError:return ImageFont.load_default()
def show(k,x,y,w,h):
 f=next(p.glob(k+'-*.png'));m=Image.open(f).convert('RGB');m.thumbnail((w,h),Image.Resampling.LANCZOS);S.paste(m,(x+(w-m.width)//2,y+(h-m.height)//2))
draw.text((18,12),'Urban Conflict 001  /  Folded interior door frame',font=font(25),fill='white')
draw.text((18,49),'1.20 × 2.20 m clear   ·   Native Godot mesh, Cycles CPU renders',font=font(16),fill=(185,200,191))
show('13',9,85,822,390);draw.text((18,479),'Installed on a 150 mm partition, from 1.55 m eye height',font=font(16),fill=(228,230,218))
show('14',8,524,407,247);show('06',425,524,407,247)
draw.text((16,779),'Pressed head and jamb meeting',font=font(15),fill=(228,230,218));draw.text((435,779),'Actual 1.4 mm folded sheet section',font=font(15),fill=(228,230,218))
S.save(p/'actual-interior-door-frame.webp',quality=88,method=6)
