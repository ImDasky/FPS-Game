"""Assemble actual Cycles proof frames into a chat review, without changing colours or tonality."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
d=Path(sys.argv[1]); dst=Path(sys.argv[2]);font='/usr/share/fonts/truetype/dejavu/DejaVuSans'
head=ImageFont.truetype(font+'-Bold.ttf',25);f=ImageFont.truetype(font+'.ttf',16);small=ImageFont.truetype(font+'.ttf',13)
page=Image.new('RGB',(968,668),(29,33,34));draw=ImageDraw.Draw(page)
draw.text((14,9),'K-PAINTED_SURFACE-003  |  Rolled service enamel',fill='#F0F4F3',font=head)
draw.text((15,45),'Actual Blender Cycles inspection • original 384 mm film profile • no simulated wear or patina',fill='#C0CDCA',font=f)
def tile(name,x,y,label,region=None):
 im=Image.open(d/name).convert('RGB')
 if region:im=im.crop(region)
 im.thumbnail((468,247),Image.Resampling.LANCZOS)
 page.paste(im,(x+(468-im.width)//2,y));draw.text((x+5,y+250),label,fill='#E3EAE7',font=f)
tile('01-beauty.png',10,77,'Formed sheet and sphere | coated steel coupon')
tile('10-formed-shifted-key.png' if (d/'10-formed-shifted-key.png').exists() else '06-two-tile.png',490,77,'Different key direction on same formed face' if (d/'10-formed-shifted-key.png').exists() else 'Two adjoining 384 mm material spans')
reg=(120,57,588,304)
tile('08-formed-close.png',10,363,'Painted film | crop from 122 mm formed view',reg)
tile('09-formed-control.png',490,363,'Matched negative | film relief and finish variation off',reg)
draw.text((15,642),'Same camera, lamp, exposure and geometry in bottom row. Actual Godot resource loads; no Godot framebuffer or target GPU claim.',fill='#BBC7C5',font=small)
page.save(dst,'WEBP',quality=93,method=6)
