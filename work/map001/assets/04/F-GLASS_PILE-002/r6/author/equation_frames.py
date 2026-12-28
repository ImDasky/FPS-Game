"""Same exact R5 CPU native triangle/opaque-background equations and studio comparisons. This changes only the two material absorption coefficients at long paths. Old frames referenced, not copied. Never native GPU screenshots."""
from pathlib import Path
import json,os,sys
P6=Path(__file__).resolve().parents[1];p5=Path(os.environ.get('COMBER_R5',P6.parent/'r5')).resolve();p4=Path(os.environ.get('COMBER_R4',P6.parent/'r4')).resolve();sr=p4/'optical-study/raster_actual.py';out=P6/'proof/equation-frames';out.mkdir(exist_ok=True,parents=True)
r=(p5/'author/equation_frames.py').read_text();start=r.index("more='''")+len("more='''");end=r.index("'''",start);known=r[start:end];token='beers=np.exp(-absorb*abs_path[:,None]);';assert known.count(token)==1
measured=json.loads((P6/'proof/measured-authored-volume.json').read_text())['results'];mu={name:row['fitted_absorption_per_m']for name,row in measured.items()}
replacement='''ext6=absorb.copy().astype(float)
 for ki,name in enumerate(NAMES,1):
  ids=obj[mask]==ki
  if name not in ("AmberHeel","OliveShoulder") or not ids.any():continue
  fres=np.asarray(mu["Amber" if name=="AmberHeel" else "Olive"])
  blend=np.clip((abs_path[ids]-.004)/.006,0,1);blend*=blend*(3-2*blend);ext6[ids]=ext6[ids]+(fres-ext6[ids])*blend[:,None]
 beers=np.exp(-ext6*abs_path[:,None]);'''
s=sr.read_text().replace("P=Path(__file__).resolve().parents[1];OUT=P/'optical-study';","P=p4;OUT=out;").replace('beers=np.exp(-absorb*trav[:,None]);',known.replace(token,replacement));exec(compile(s,str(sr),'exec'),{'__file__':str(sr),'P5':p5,'p4':p4,'out':out,'mu':mu})
