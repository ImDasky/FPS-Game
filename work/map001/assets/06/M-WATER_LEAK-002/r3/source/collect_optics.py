"""Collect true independently path-traced original R3 snapshots; don't infer motion or replace a missing shot."""
from pathlib import Path
import hashlib,json,sys,shutil,subprocess,os
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parents[1];source,originals=map(lambda v:Path(v).resolve(),sys.argv[1:3]);d=R/'previews';d.mkdir(exist_ok=True)
lst=[];description=None
for q in sorted(source.rglob('lip-render-provenance.json')):
 j=json.loads(q.read_text());description=j['renderer']
 for rec in j['shots']:
  path=q.parent/rec['physical_new_patch']
  if not path.exists():continue
  fn=rec['physical_new_patch'];shutil.copyfile(path,d/fn);z=rec.copy();z['sha256']=hashlib.sha256(path.read_bytes()).hexdigest();lst.append(z)
p=d/'lip-render-provenance.json';p.write_text(json.dumps({'renderer':description,'shots':lst},indent=2)+'\n')
subprocess.run([sys.executable,str(R/'source/compose_views.py'),str(originals),str(d),str(d)],check=True)
shots=sorted([q for q in lst if q['name'].startswith('grazing')],key=lambda i:i['phase'])
if len(shots)>1:
 # Common crop in the same measured full camera, no recentering of the bead or enlargement presented as another camera.
 ys=[x['crop_xyxy_bottom_origin']for x in shots];x0=min(v[0]for v in ys);y0=min(v[1]for v in ys);x1=max(v[2]for v in ys);y1=max(v[3]for v in ys)
 bg=Image.open(originals/'grazing-wet.png').convert('RGB');W,H=bg.size;ww=x1-x0;hh=y1-y0;scale=4;images=[]
 for sh in shots:
  shell=bg.crop((x0,H-y1,x1,H-y0));aa,bb,cc,dd=sh['crop_xyxy_bottom_origin'];raw=Image.open(d/sh['physical_new_patch']).convert('RGB');shell.paste(raw,(aa-x0,y1-dd));images.append(shell.resize((ww*scale,hh*scale),Image.Resampling.NEAREST))
 sheet=Image.new('RGB',(len(shots)*(ww*scale+8)+8,hh*scale+64),'#172024');draw=ImageDraw.Draw(sheet);draw.text((8,5),'Rillwell  /  actual phases of pinned water  /  Cycles CPU, matched fixed grazing camera',fill='#ffffff')
 for i,(im,q) in enumerate(zip(images,shots)):
  xx=8+i*(ww*scale+8);sheet.paste(im,(xx,25));draw.text((xx,32+hh*scale),f'{8.4*q["phase"]:.2f}s | lens {100*q["fill_fraction"]:.0f}% filled',fill='#e1e4df')
 sheet.save(d/'captured-fill-hold-release.png',optimize=True)
 print('motion phases measured',[(q['phase'],q['fill_fraction'])for q in shots])
