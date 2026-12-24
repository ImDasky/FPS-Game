"""Does the original authored microfilm wrap more sharply than normal neighbors, or contain a secondary half-tile clone? Bounded numerical checks, not proof no observer can ever see a full-period repeat."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
from PIL import Image
p=Path(sys.argv[1]);out={}
for role in ('BaseColor','Roughness','NormalGL'):
 a=np.array(Image.open(p/'source/native/material'/('TEX_Frame_Powder_'+role+'.png')).convert('RGB'),dtype=float)
 channels=(0,1) if role=='NormalGL' else (0,);stats={}
 for c in channels:
  z=a[:,:,c];e=z-z.mean();dy=abs(np.roll(z,-1,0)-z);dx=abs(np.roll(z,-1,1)-z);std=float((e*e).sum())
  corr=lambda ax,n:float((e*np.roll(e,n,ax)).sum()/std) if std>0 else 0.0
  stats[str(c)]={'x_seam_mean_adjacent_ratio':float(dx[:,-1].mean()/dx.mean()),'y_seam_mean_adjacent_ratio':float(dy[-1].mean()/dy.mean()),'x_half_period_corr':corr(1,z.shape[1]//2),'y_half_period_corr':corr(0,z.shape[0]//2)}
 out[role]=stats
out['note']='64 mm physical periodic tile. Quantized nearly-constant pigment base has many zero neighbor differences; primary optical evidence is roughness and x/y normal slopes. These measurements detect secondary exact clones and obvious wrong tile edges, not an anti-repetition certificate for every possible UV or exposure.'
(p/'receipt/film-tiling.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
