from pathlib import Path
from PIL import Image,ImageDraw
import gzip,json
p=Path(__file__).resolve().parent
with gzip.open(p/'records/polygons.json.gz','rt') as f:data=json.load(f)
for key in [1,2]:
    im=Image.new('RGB',(3840,2400),'#111e24')
    draw=ImageDraw.Draw(im)
    for i in range(0,3841,120):
        draw.line((i,0,i,2400),fill='#22333b',width=2)
    for j in range(0,2401,120):
        draw.line((0,j,3840,j),fill='#22333b',width=2)
    for z in (1,key) if key==2 else (1,):
        for level,*polys in data:
            if level!=-24.4:continue
            for poly in polys[z-1]:
                q=[((x-4580)*12,(-y-3060)*12) for x,y in poly]
                draw.polygon(q,fill=('#cf733e' if z==1 else '#6cc9c5'))
    im.resize((1280,800),Image.Resampling.LANCZOS).save(p/'plates'/('map-'+('before' if key==1 else 'after')+'.png'))
