from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,hashlib,numpy as np
r=Path(__file__).resolve().parents[1];s=r.parent/'r1';p=r/'previews';q=s/'previews';h=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
now=json.loads((r/'evidence/optical-exact-restore.json').read_text())['active_exact_restore'];old=json.loads((s/'evidence/optical-exact-restore.json').read_text())['active_exact_restore']
for n in ['alcove','doorway']:
 assert json.loads((r/'evidence'/f'{n}-optical.json').read_text())['selected_native_frame']==json.loads((s/'evidence'/f'{n}-optical.json').read_text())['selected_native_frame']==16
 assert now[n]['donor_clear_sha256']==old[n]['donor_clear_sha256']
o=Image.new('RGB',(1158,1350),(21,25,27));d=ImageDraw.Draw(o);font=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n)
def put(x,y,t,size=15,c=(215,220,216)):d.text((x,y),t,font=font(size),fill=c)
put(15,10,'ASHBROOK R2 / chipped thinner forms',28,(241,238,228));put(17,49,'Same actual native poses, original room source cameras, same plaster textures and same macro lighting.',16)
for n,y in [('alcove',92),('doorway',348)]:
 put(14,y-23,'Near room source' if n=='alcove'else 'Wide source room',16)
 a=now[n]['actual_minmax_image_bbox'];b=old[n]['actual_minmax_image_bbox'];box=(min(a[0],b[0])-12,min(a[1],b[1])-12,max(a[2],b[2])+12,max(a[3],b[3])+12)
 for j,(f,tag) in enumerate([(p/f'{n}-clear.png','OFF'),(q/f'{n}-active.png','R1'),(p/f'{n}-active.png','R2')]):
  im=Image.open(f).convert('RGB');dr=ImageDraw.Draw(im);dr.rectangle(box,outline=(207,203,155),width=2);im.thumbnail((372,225));o.paste(im,(8+j*385,y));put(15+j*385,y+6,tag,15,(255,253,245))
for tag,y,title in [('pbr',642,'Original shared plaster material, actual native geometry at enlarged macro scale'),('clay',963,'Neutral clay, same actual macro camera and light — no texture assistance')]:
 put(15,y-30,title,16,(236,237,231))
 for k,(base,label) in enumerate([(q,'R1'),(p,'R2')]):
  im=Image.open(base/f'actual-native-flake-macro-{tag}.png').convert('RGB');im=im.resize((559,264),Image.Resampling.LANCZOS);o.paste(im,(10+k*580,y));put(17+k*580,y+5,label,17,(246,246,241))
put(18,1244,'Both chips are now thinner and less jewel-like; intended art is at 2–3 cm scale. Macro shows remaining sharp stylization.',15)
put(18,1284,'Actual CPU source-camera and actual native source mesh renders; live GPU and whole project quality are still held.',14)
primary=p/'Ashbrook-R2-actual-room-PBR-clay-comparison.jpg';o.save(primary,quality=92,subsampling=0,optimize=True);assert primary.stat().st_size<=350000
macro={'scope':'Exact R1/R2 source macro script/camera/original plaster map and neutral clay config. New geometry from actual native imports. Same original source room cameras and phase16. CPU source comparison; no GPU/PBR native parity.','actual_macro_render_script_unchanged':h(r/'source/render_native_flake_macro.py')==h(s/'source/render_native_flake_macro.py'),'actual_before_after_preview_sha256':h(primary),'actual_macro_view_pairs':{tag:{'R1':h(q/f'actual-native-flake-macro-{tag}.png'),'R2':h(p/f'actual-native-flake-macro-{tag}.png')}for tag in ['pbr','clay']}}
assert macro['actual_macro_render_script_unchanged'];(r/'evidence/actual-matched-room-PBR-clay-review.json').write_text(json.dumps(macro,indent=2)+'\n')
print(primary.stat().st_size,h(primary))
