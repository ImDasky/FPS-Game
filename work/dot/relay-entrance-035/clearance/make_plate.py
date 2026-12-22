"""Make a review sheet from unmodified top-down Blender crops."""
import argparse,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent
ap=argparse.ArgumentParser()
ap.add_argument('--evidence',type=Path,default=P/'evidence')
E=ap.parse_args().evidence
def font(size,bold=False):
    try:return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
    except OSError:return ImageFont.load_default(size=size)
r=json.loads((E/'swept-clearance.json').read_text())
rec=r['cases']['stock_right']['results']
rows=[next(v for v in rec if v['gauge']==k and v['station_x_m']==.60) for k in ['narrow_tall','wide_tall']]
board=Image.new('RGB',(1548,859),(246,244,238));d=ImageDraw.Draw(board);ink=(29,41,45);gray=(79,91,92)
def title(x,y,s,n=18,c=ink,b=False):d.text((x,y),s,font=font(n,b),fill=c)
title(25,17,'RELAY 05    /    OFFLINE GRAYBOX DIAGNOSTIC    /    SOURCE-REBUILT STOCK',17,(12,99,97),True)
title(25,42,'The line fits. The wider envelope touches.',38,ink,True)
title(26,102,'Same right-hand screen, same path center at X = +0.60 m, same test height. Only the test radius changes.',22,gray)
for x,n,name,row in zip((25,787),('0.18 m radius   /   clear','0.30 m radius   /   contacts the screen'),('clear-narrow.png','contact-wide.png'),rows):
    title(x,158,n,24,ink,True)
    im=Image.open(E/'renders'/name).convert('RGB')
    board.paste(im.resize((736,530),Image.Resampling.LANCZOS),(x,200))
    if row['signed_surface_gap_m']>=0:
        msg=f"{row['signed_surface_gap_m']*1000:.0f} mm nearest surface gap in this fixture."
    else:msg=f"{abs(row['signed_surface_gap_m'])*1000:.0f} mm overlap relative to nearest surface."
    title(x,745,msg,20,gray)
title(25,788,'Dashed = unchanged thin line   •   colored rails = footprint limits in the crop   •   dot/bar = measured nearest point',19,gray)
title(25,820,'Blender render-mesh contact only. These are authored test shapes, not player dimensions or engine collision.',19,ink,True)
board.save(E/'relay-clearance-comparison.jpg',quality=94,subsampling=0,optimize=True)
