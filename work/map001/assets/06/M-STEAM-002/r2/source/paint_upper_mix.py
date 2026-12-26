"""R2 alters ONLY the dispersing upper masks of the retained R1 native Fell
atlas. Convolves / shears authored mass, does not add random detail, silhouettes
or extra brightness. Real game metres and source fold are embodied by mesh.
"""
import numpy as np,json,hashlib
from scipy.ndimage import gaussian_filter1d
from pathlib import Path
from PIL import Image
r=Path(__file__).resolve().parents[1];src=r.parent/'production/TEX_URB_FellCondensation_Opacity.png';q=np.array(Image.open(src).convert('RGBA'));out=q.copy();y=(1-(np.arange(q.shape[0])+.5)/q.shape[0]);u=np.arange(96)
sm=lambda x: np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
rows=[]
for k in range(3):
 o=q[:,128*k+16:128*k+112,3].astype(float);n=o.copy()
 for j,v in enumerate(y):
  w=sm((v-.29)/.35);v2=sm((v-.36)/.54);f=(.48+.30*np.sin((v-.18)*np.pi*2.2+.52*k))*v2
  if w<=0:continue
  # Whole-row soft dispersal with two unequal folded tails. Shifted texture
  # is cropped to the same 96 authored pixels and same transparent gutter.
  sg=(1 if k!=1 else -1);row=o[j];blur=gaussian_filter1d(row,1.05+4.1*v2,mode='constant');wide=gaussian_filter1d(row,2.+6.0*v2,mode='constant');shift=lambda a,z:np.interp(u-z,u,a,left=0,right=0)
  roll=.48*shift(blur,sg*(-3.5-5.*v2))+(.32+.11*f)*shift(wide,sg*(4+14*v2))+(.2-.11*f)*shift(wide,-sg*(7.+10*v2))
  if roll.sum()>0:roll*=row.sum()/roll.sum()
  n[j]=np.minimum(241, (1-w)*row+w*roll)
 out[:,128*k+16:128*k+112,3]=np.uint8(np.rint(n))
 rows.append((float(np.max(np.abs(n[y<=.29]-o[y<=.29]))),int(np.sum(o[y>.49])),int(np.sum(np.rint(n[y>.49])))))
p=r/'production/TEX_URB_FellRolledUpper_002.png';Image.fromarray(out,'RGBA').save(p,optimize=True,compress_level=9)
(r/'evidence/atlas-substitution.json').write_text(json.dumps({'source_R1_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'R2_digest':hashlib.sha256(p.read_bytes()).hexdigest(),'lower_29pct_max_alpha_change_then_upper_row_sums_old_new':rows,'limits':'2D opacity mass is not physical fluid density. Same RGB/guard treatment; no new layers or increased emitter opacity.'},indent=2)+'\n')
