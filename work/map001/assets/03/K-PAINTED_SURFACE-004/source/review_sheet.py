#!/usr/bin/env python3
"""Collate *actual* separately rendered geometry/material photographs and compare their exact matched frames. Never generate texture proof by drawing it."""
import sys,json,hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
import numpy as np
d=Path(sys.argv[1]); inputs=[Path(i) for i in sys.argv[2:]];assert len(inputs)>0;dest=d/'preview'/'final';dest.mkdir(exist_ok=True,parents=True)
h=lambda b:hashlib.sha256(b).hexdigest()
def put(p,b):
 if p.exists(): assert p.read_bytes()==b,p
 else: p.write_bytes(b)
ledger={}
for src in inputs:
 for n,record in json.loads((src/'render-ledger.json').read_text()).items():
  path=src/(n+'.png');raw=path.read_bytes();assert h(raw)==record['sha256'];ledger[n] = (record,raw)
assert {k[:2] for k in ledger}=={str(i).zfill(2) for i in range(1,8)}
for n,(record,raw) in sorted(ledger.items()):put(dest/(n+'.png'),raw)
put(d/'evidence'/'render-ledger-final.json',(json.dumps({n:v[0] for n,v in sorted(ledger.items())},indent=2)+'\n').encode())
ordered={int(n[:2]):p for p in dest.glob('*.png') for n in [p.stem]}
a,b=[np.array(Image.open(ordered[i]).convert('RGB'),dtype=float) for i in [2,3]]
la,lb=[ledger[ordered[i].stem][0] for i in [2,3]]
for k in ('native_beam','native_sphere','production_include','width_m','camera','rotation_quaternion','max_spp','denoised'):assert la[k]==lb[k],k
diff=np.abs(a-b);ind=json.loads((d/'evidence'/'independent-agent01-shared-scope.json').read_text())
for key,v in ind['image_pins'].items():assert h((dest/key).read_bytes())==v
result={'asset_id':'K-PAINTED_SURFACE-004','raster_provenance':'Actual Blender Cycles CPU of exact Godot solids, using the evaluated production shader include. No texture substitute, target GPU, native graphical output or scan claim.','matched_control':'02 vs 03; same material pigment, formed trim mesh, transform, 29.5 mm frame, orientation, lamp and samples; only profile normal and local finish roughness flattened.','all_pixel_mean_absolute_change_rgb8':round(float(diff.mean()),5),'independent_region_method':'Separately checked producer of original shared powder pattern, not shared shader author; strip regions/values and pins kept in independent-agent01-shared-scope.json.','independent_actual_regions':ind['compared_macro_regions'],'not_a_quality_certificate':True,'integrated':False,'native_graphics':False}
put(d/'evidence'/'matched-visuals.json',(json.dumps(result,indent=2)+'\n').encode())
bg='#17201f';paper='#f2f3eb';muted='#b8c5bd';mint='#b7d1ad'
board=Image.new('RGB',(1032,854),bg);draw=ImageDraw.Draw(board)
def font(size,bold=False):
 try:return ImageFont.truetype('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf',size)
 except OSError:return ImageFont.load_default()
def label(pos,value,size=18,col=paper,bold=False):draw.text(pos,value,font=font(size,bold),fill=col)
label((22,14),'MAP 001  /  SURFACE LAB',15,mint,True);label((22,37),'Powder-coated architectural trim',32,paper,True)
label((22,82),'How the same satin finish behaves on a bend, a sphere and a flat sheet.',18,muted)
def tile(i,box,title,sub):
 x,y,w,hh=box; im=Image.open(ordered[i]).convert('RGB'); im.thumbnail((w,hh),Image.Resampling.LANCZOS);draw.rectangle([x,y,x+w,y+hh],fill='#252c2b');board.paste(im,(x+(w-im.width)//2,y+(hh-im.height)//2));label((x,y+hh+8),title,17,paper,True);label((x,y+hh+33),sub,15,muted)
tile(1,(22,120,484,245),'01 / Formed trim and sphere','Both receive the same 64 mm material field.')
tile(7,(527,120,483,245),'07 / Sheet, two repeats each way','Physical 128 mm swatch under the studio light.')
tile(2,(22,444,484,245),'02 / Actual grazing highlight','The fine irregularity is visible in the light band.')
tile(3,(527,444,483,245),'03 / Matched smooth control','Same pigment, camera, geometry and light.')
draw.line((22,763,1010,763),fill='#414e47',width=1)
label((22,782),'Actual Godot test geometry, CPU-rendered in Cycles from the original material fields.',16,paper)
label((22,811),'Not a game screenshot, hardware performance test or photogrammetry scan.',15,muted)
board.save(d/'preview'/'K004-actual-review.webp',quality=89,method=6)
print(len(ledger),result['all_pixel_mean_absolute_change_rgb8'],h((d/'preview'/'K004-actual-review.webp').read_bytes()))
