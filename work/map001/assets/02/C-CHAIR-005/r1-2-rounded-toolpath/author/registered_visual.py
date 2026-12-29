"""Use only the two fixed, actually rendered first-person source close-ups; equal crops, no pixel edits. Optional command argument is the previous asset directory (sibling valwen-nested by default)."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys
r=Path(__file__).resolve().parents[1];old=Path(sys.argv[1])if len(sys.argv)>1 else r.parent/'valwen-nested';c=Image.new('RGB',(1022,599),(21,29,31));d=ImageDraw.Draw(c);font='/usr/share/fonts/truetype/artifacts/carlito/Carlito_400Regular.ttf';bold=font.replace('400Regular','700Bold');d.text((15,12),'VALWEN  /  TWO ACTUAL CUT-EDGE REVISIONS',font=ImageFont.truetype(bold,32),fill='#f3f4ed');d.text((16,55),'One fixed camera, same hardwood texture and lighting.',font=ImageFont.truetype(font,21),fill='#cbd8d3')
for i,(folder,lab)in enumerate([(old,'Original: shoulders and angular grip'),(r,'Re-cut: rounded shoulders and grip')]):
 im=Image.open(folder/'previews/handhole.png').convert('RGB');raw=im.crop((2,116,598,365));raw.thumbnail((494,222));x=13+509*i;c.paste(raw,(x,95));d.text((x+2,316),lab,font=ImageFont.truetype(bold,22),fill='white');bb=im.crop((180,256,402,332)).resize((496,169),Image.Resampling.LANCZOS);c.paste(bb,(x,359));d.text((x+2,531),'Same crop at 2.2x; no retouching',font=ImageFont.truetype(font,17),fill='#c5d0d0')
d.text((15,568),'Actual 3D source / Cycles CPU. Shape, clearance and four-chair fit verified separately in Godot.',font=ImageFont.truetype(font,17),fill='#bac7c2');c.save(r/'previews/Valwen-Actual-Rounded-Shoulder-and-Grip.jpg',quality=94,subsampling=0)
