"""No generated art: collate and quantify only actual matched final render files."""
from pathlib import Path
import hashlib,json,sys
from PIL import Image,ImageDraw,ImageFont
import numpy as np
p=Path(sys.argv[1]);out=Path(sys.argv[2]);pro=Path(sys.argv[3]);ledger=json.loads((p/'render-ledger.json').read_text());pairs=[('01-assembled','02-identical-no-mesh','wide'),('03-aperture-macro','04-aperture-negative','aperture'),('05-returned-hem','06-identical-flat-shell','back')]
metrics={'scope':'RGB absolute difference of actual final full render pairs; same lens, camera and lights within a pair. Closed physical shell tests are independent of these pixel measurements.','pairs':{}}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
CW=840;head=60;band=239;im=Image.new('RGB',(CW,head+3*band+32),'#182022');d=ImageDraw.Draw(im)
try: font=ImageFont.truetype('DejaVuSans.ttf',15);small=ImageFont.truetype('DejaVuSans.ttf',13);title=ImageFont.truetype('DejaVuSans.ttf',23)
except OSError: font=small=title=ImageFont.load_default()
d.text((14,8),'Folded enamel and woven screen',font=title,fill='#f2f2e9');d.text((15,37),'Actual Godot mesh in Blender Cycles  /  verified original shader-field inputs',font=small,fill='#aec7c1')
labels=[('Assembled  ·  400 mm nominal width','Same view  ·  screen removed'),('Close at the aperture','Same light and camera  ·  opening empty'),('Back edge  ·  formed 180° return','Wrong flat control  ·  hem omitted')]
for i,(pos,neg,view) in enumerate(pairs):
 a=Image.open(p/(pos+'.png')).convert('RGB');b=Image.open(p/(neg+'.png')).convert('RGB');assert a.size==b.size and ledger[pos]['view']==ledger[neg]['view']
 aa=np.asarray(a,dtype=np.float32);bb=np.asarray(b,dtype=np.float32);delta=np.abs(aa-bb);rr={'ref':pos,'control':neg,'input_sha256':[sha(p/(pos+'.png')),sha(p/(neg+'.png'))],'mean_absolute_rgb_8bit':float(delta.mean()),'pixels_mean_diff_at_least_3_of_255':int(np.count_nonzero(np.mean(delta,axis=2)>=3)),'pixels_total':int(a.width*a.height)}
 if view!='back':
  v=ledger[pos]['view'];target=np.array(v['target']);back=np.array(v['pos'])-target;back/=np.linalg.norm(back);ecc=np.cross([0.,1.,0.],back);ecc/=np.linalg.norm(ecc);up=np.cross(back,ecc)
  x=(np.arange(a.width)+.5-a.width/2)*v['ortho']/a.width;y=(a.height/2-(np.arange(a.height)+.5))*v['ortho']/a.width
  xy=target[None,None,:]+x[None,:,None]*ecc[None,None,:]+y[:,None,None]*up[None,None,:];xyz=xy+((-0.011-xy[:,:,2])/back[2])[:,:,None]*back
  core=(np.abs(xyz[:,:,0])<.110)&(np.abs(xyz[:,:,1])<.055);outside=(np.abs(xyz[:,:,0])>.145)|(np.abs(xyz[:,:,1])>.088)
  for key,mask in [('projected_aperture_core',core),('well_outside_aperture',outside)]:
   rr[key]={'pixels':int(mask.sum()),'mean_absolute_rgb8':float(delta[mask].mean()) if np.any(mask) else None}
 metrics['pairs'][view]=rr
 for j,img in enumerate((a,b)):
  y0=head+i*band;x0=12+j*413;d.text((x0,y0+4),labels[i][j],font=font,fill='#edebe3');img.thumbnail((399,207),Image.Resampling.LANCZOS);im.paste(img,(x0+(399-img.width)//2,y0+27))
d.text((14,head+band*3+6),'Detached inspection fixture; not a captured game frame or a new inventory asset.',font=small,fill='#aec7c1')
im.save(out,format='WEBP',quality=89,method=5);pro.write_text(json.dumps(metrics,indent=2)+'\n')
