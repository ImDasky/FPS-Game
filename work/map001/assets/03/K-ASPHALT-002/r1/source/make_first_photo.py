from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,hashlib
r=Path(__file__).resolve().parents[1];p=r/'previews';card=Image.new('RGB',(836,317),(32,40,43));draw=ImageDraw.Draw(card);f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14);frames={q['name']:q for q in json.load(open(p/'actual-matched-frames.json'))['frames']}
for i,(name,lab) in enumerate([('02-exposed-road-identical-view.png','Unfilled asphalt bed'),('01-after-rain.png','After rain / same bed and light')]):
 assert hashlib.sha256((p/name).read_bytes()).hexdigest()==frames[name]['sha256']
 im=Image.open(p/name).convert('RGB');im.thumbnail((405,252));x=10+415*i;card.paste(im,(x,35));draw.text((x+3,7),lab,font=f,fill='white')
draw.text((12,294),'K-ASPHALT-002 · 42cm physical witness · Cycles CPU from Godot-imported geometry · under review',font=f,fill=(180,197,199));card.save(p/'Serein-wet-dry-first-look.jpg',quality=92,subsampling=0)
