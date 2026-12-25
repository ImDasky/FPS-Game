"""A contact display of actual, same-release source-derived inspection frames. It cannot synthesize or re-light 3D imagery."""
import sys,hashlib,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
d=Path(sys.argv[1]).resolve();p=d/'preview/final';r={}
def read(n):
 f=next(p.glob(f'{n:02}-*.png'));r[f.name]=hashlib.sha256(f.read_bytes()).hexdigest();return Image.open(f).convert('RGB')
im=read(1);im.save(p/'actual-recessed-window.webp',quality=93,method=6)
op=Image.new('RGB',(1180,970),(24,29,29));dd=ImageDraw.Draw(op);face=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',21);ti=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',29)
dd.text((18,14),'MAP 001  /  RECESSED PICTURE WINDOW',font=ti,fill=(243,239,226));dd.text((18,56),'Open frame • actual original native geometry shown in Cycles • no glass is supplied',font=face,fill=(182,198,201))
for j,n,caption in [(0,1,'At 1.55 m, looking into the existing service room'),(1,3,'Four actual cut rails and returned exterior lip'),(2,6,'Exposed section with real open mounting channels'),(3,8,'Textureless: profile and deep bead seat')]:
 a=read(n);a.thumbnail((568,392),Image.Resampling.LANCZOS);x=14+584*(j%2);y=95+426*(j//2);op.paste(a,(x+(568-a.width)//2,y));dd.text((x+3,y+392),caption,font=face,fill=(237,235,221))
op.save(p/'actual-window-inspection.webp',quality=92,method=6);(d/'verified/preview-origins.json').write_text(json.dumps({'use':'Original exact PNG proof -> lossily scaled presentation WebP only, no cosmetic alteration or generated content.','actual':r},indent=2)+'\n')
