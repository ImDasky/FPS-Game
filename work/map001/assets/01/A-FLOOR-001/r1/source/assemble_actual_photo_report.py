"""Only crop, scale, label and hash true source camera files. Does not paint, depth-boost or create an asset photograph."""
from pathlib import Path
import sys,json,hashlib
from PIL import Image,ImageDraw,ImageFont
import numpy as np
r=Path(sys.argv[1]);p=r/'previews';font=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n);tags='eye close photo-flat clay flat neutral quarter top wire'.split();meta={}
for tag in tags:
 file=p/('native-'+tag+'.png');j=json.loads((p/('native-'+tag+'.json')).read_text());assert hashlib.sha256(file.read_bytes()).hexdigest()==j['sha256'];meta[tag]=j
for a,b in [('close','photo-flat'),('clay','flat')]:
 for k in ('camera_world_godot_m','look_world_godot_m','focal_mm','samples'):assert meta[a][k]==meta[b][k]
def make_sheet(name,entries,subtitle,w=540):
 h=int(w*545/816);n=len(entries);nr=(n+1)//2;s=Image.new('RGB',(2*w,nr*(h+54)+54),(23,26,29));d=ImageDraw.Draw(s)
 for k,(tag,a,b) in enumerate(entries):
  x=(k%2)*w;y=(k//2)*(h+54);im=Image.open(p/('native-'+tag+'.png')).convert('RGB').resize((w,h),Image.Resampling.LANCZOS);s.paste(im,(x,y+48));d.text((x+11,y+4),a,font=font(18),fill='white');d.text((x+11,y+27),b,font=font(13),fill=(198,205,213))
 yy=nr*(h+54);d.text((12,yy+7),'ROWAN  /  A-FLOOR-001  |  '+subtitle,font=font(15),fill=(229,234,238));d.text((12,yy+30),'Godot native mesh arrays photographed in Blender CPU; no hardware render or gameplay claim.',font=font(12),fill=(188,197,210));s.save(p/name,quality=89,method=6)
make_sheet('Rowan-real-depth-control.webp',[('close','Actual milled timber','Grazing light on raised bevels and cut ends'),('photo-flat','Same photographs, geometrically flat','Same colour, roughness and GL normal; no trim depth'),('clay','Textureless actual geometry','Uniform gray; normal maps OFF'),('flat','Textureless solid control','No finger geometry; same lens and rake')],'Matched optical and clay controls')
make_sheet('Rowan-neutral-module-and-topology.webp',[('neutral','Player height, diffuse room light','Actual 1.55m eye; no artificial wear or recolour'),('quarter','Three-quarter module','Single 2m bay and its real bonded subfloor'),('top','Registered parquet composition','Sixteen 0.50m fields; 391 separate strips'),('wire','Physical topology at grazing angle','Close view of the true native mesh edges')],'Reusable floor only; furnished fixture documented separately',w=485)
Image.open(p/'native-neutral.png').convert('RGB').save(p/'Rowan-neutral-player-height.webp',quality=89,method=6)
delta={}
for a,b in [('close','photo-flat'),('clay','flat')]:
 A=np.asarray(Image.open(p/('native-'+a+'.png')).convert('RGB'),dtype='f');B=np.asarray(Image.open(p/('native-'+b+'.png')).convert('RGB'),dtype='f');mean=np.abs(A-B).mean(2);delta[a+'__'+b]={'image_dimensions':list(A.shape[:2][::-1]),'area_absmean_difference_over_6_sRGB_levels':int((mean>6).sum()),'area_absmean_difference_over_12':int((mean>12).sum()),'absmean_per_pixel_P50_95_99_max':np.percentile(mean,[50,95,99,100]).tolist(),'observation':'Difference along the true finished stave lips and butt joints; identical camera/control, no combined-frame GPU claim.'}
(r/'checks/registered-optics-and-clay.json').write_text(json.dumps({'asset':'A-FLOOR-001 Rowan native R1','original_captures':{n:meta[n]['sha256'] for n in tags},'separately_registered_controls':delta,'qualification':'Matched optical negative keeps true photos/normal/roughness projected across a flat coplanar replacement. Gray pair disables these channels in both views. Rendered only in Blender CPU from measured source, no achieved target FPS or AAA score implied.'},indent=2)+'\n')
