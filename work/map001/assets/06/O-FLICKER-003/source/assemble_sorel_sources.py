"""Assemble actual raw PNG endpoints; class measurements derive from independent
camera→triangle trace, not arbitrary bright-pixel masks."""
from pathlib import Path
import argparse,json,hashlib,shutil
from PIL import Image,ImageDraw,ImageFont
import numpy as np
ap=argparse.ArgumentParser();ap.add_argument('--render-dir',required=True,type=Path);src=ap.parse_args().render_dir;r=Path(__file__).resolve().parents[1];pr=r/'previews';pr.mkdir(exist_ok=True)
a=[['00-steady-original','01-restrained-cool-plateau','02-wrong-source-only'],['00-optic-original','01-optic-paired','02-optic-split']]
rg={};sh=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for row in a:
 for n in row:
  fn=src/(n+'.png');im=Image.open(fn).convert('RGB');rg[n]=np.asarray(im);im.save(pr/(n+'.webp'),'WEBP',quality=90,method=6)
rec=json.loads((src/'actual-projection-check.json').read_text())
metrics={}
for k,s,grp in [('matched',2,a[0]),('under',4,a[1])]:
 mask=np.load(src/(k+'-primary-rays.npy'))
 if k=='matched':sliced=[rg[n][::s,::s]for n in grp]
 else:
  x0,y0,x1,y1=json.loads((src/'under-states.json').read_text())['projected_rgb_crop']
  # original sample rays struck (4*x+.5,4*y+.5) in full-frame space
  py=np.arange(mask.shape[0])*s;px=np.arange(mask.shape[1])*s;yy=(py>=y0)&(py<y1);xx=(px>=x0)&(px<x1);mask=mask[np.ix_(yy,xx)];iy=py[yy]-y0;ix=px[xx]-x0
  sliced=[rg[n][np.ix_(iy,ix)]for n in grp]
 assert sliced[0].shape[:2]==mask.shape,(sliced[0].shape,mask.shape)
 m={}
 for z,lab in [(1,'restricted_receiver'),(2,'unlit_hardware'),(3,'visible_opal')]:
  ok=mask==z
  m[lab]={'actual_sampled_pixel_count':int(ok.sum())}
  if ok.any():
   vals=[b[ok].astype(float) for b in sliced];m[lab].update({'avg_displayed_rgb_original':np.round(vals[0].mean(axis=0),3).tolist(),'paired_minus_base_rgb_codes':np.round((vals[1]-vals[0]).mean(axis=0),3).tolist(),'wrong_source_only_minus_base_rgb_codes':np.round((vals[2]-vals[0]).mean(axis=0),3).tolist(),'paired_minus_wrong_rgb_codes':np.round((vals[1]-vals[2]).mean(axis=0),3).tolist()})
 metrics[k]=m
fontpath=Path('/usr/share/fonts/truetype/dejavu');font=lambda z,b=False:ImageFont.truetype(str(fontpath/('DejaVuSans-Bold.ttf'if b else 'DejaVuSans.ttf')),z)
card=Image.new('RGB',(928,555),(21,29,32));g=ImageDraw.Draw(card)
g.text((15,10),'SOREL  /  SERVICE WHITE',font=font(24,True),fill='#ebe8df');g.text((16,42),'Actual installed shelf source  •  same camera and energy per pair',font=font(15),fill='#beccc7')
for i,t in enumerate(['01   Original warmth','02   Correct: lamp + optical strip','03   Control: lamp only']):
 xx=14+i*303;g.text((xx,82),t,font=font(14,True),fill='#f2e8cb')
 for iy,row in enumerate(a):
  im=Image.fromarray(rg[row[i]]); im=im.resize((296,185) if iy==0 else (296,164),Image.Resampling.LANCZOS);card.paste(im,(xx,106 if iy==0 else 325))
g.text((15,298),'A    Shelf recess and original plaster wall',font=font(14),fill='#dcdedb');g.text((15,499),'B    Under the return: the light strip itself is now physically visible.',font=font(14),fill='#dcdedb');g.text((15,528),'Blender Cycles CPU on Godot-derived geometry. Original light/mat values; not an in-game screenshot.',font=font(13),fill='#a9babd')
card.save(pr/'Sorel-Matched-Actual.webp','WEBP',quality=86,method=6)
for n in ['source-state-index.json','under-states.json','actual-projection-check.json']:shutil.copyfile(src/n,r/'evidence'/n)
doc={'asset':'O-FLICKER-003','provenance':'Real 116-spp CPU source wash and separate 148-spp close matte/optic from original native shelf. Fixed core native light/lens energy; restrained color drift only. Masks traced on actual geometry of the same camera and pose. Means of fixed samples; no conversion of noisy independent PNGs into certifiable photometry; not a native framebuffer or full pass.','source_png_sha':{n:sh(src/(n+'.png'))for rr in a for n in rr},'actual_endpoint_class_metrics':metrics,'primary':'previews/Sorel-Matched-Actual.webp','primary_sha256':sh(pr/'Sorel-Matched-Actual.webp')}
(r/'evidence/actual-source-comparison.json').write_text(json.dumps(doc,indent=2)+'\n')
print(json.dumps(metrics,indent=1))
