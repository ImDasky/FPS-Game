"""Compose only the real paired CPU-rendered source pictures into a phone-readable review plate. Same camera/lights; no retouching. Individual original PNGs remain available."""
from PIL import Image,ImageOps,ImageDraw,ImageFont
from pathlib import Path
import sys
r=Path(sys.argv[1]);orig=Path(sys.argv[2]);a=Image.open(orig/'previews/beauty.png').convert('RGB');b=Image.open(r/'previews/beauty.png').convert('RGB');assert a.size==b.size==(900,660)
def f(n,mono=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('Mono'if mono else '')+'.ttf',n)
im=Image.new('RGB',(840,934),'#1c2628');d=ImageDraw.Draw(im);d.text((22,18),'MERE / THE BLANKET TURN',font=f(30),fill='#edf2ea');d.text((22,60),'C-BED_MATTRESS-001  /  matched actual mesh renders',font=f(18,True),fill='#bfcdc6')
# Same physical crop on each frame, large enough to see the breakthrough without zooming.
for i,(img,cap) in enumerate([(a,'01   BEFORE   /   mattress showing through the throw'),(b,'02   REBUILT  /   cloth folds outside the mattress')]):
 y=103+i*390;d.text((22,y),cap,font=f(19,True),fill='#eaf0e7');crop=img.crop((308,248,863,540));crop=ImageOps.fit(crop,(796,335),method=Image.Resampling.LANCZOS);im.paste(crop,(22,y+35))
d.text((22,891),'Blender CPU  /  verified source  /  not a Godot gameplay frame',font=f(16,True),fill='#b4c2bd');im.save(r/'previews/Mere-actual-blanket-comparison.webp',quality=92,method=5)
