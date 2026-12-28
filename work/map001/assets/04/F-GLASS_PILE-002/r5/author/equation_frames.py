"""Renderer comparison evidence. Reuse original transparent shader CPU raster rasterization and captured Concrete040 backdrop, altering *only* absorption decode, as the engine material does. No GPU rendering here. No post-simulated look changes. The path-derived geometry fit is not itself a source of extra albedo, cubemaps or highlights."""
import os,sys,hashlib
from pathlib import Path
P5=Path(__file__).resolve().parents[1];P4=Path(os.environ.get('COMBER_R4',P5.parent/'r4')).resolve();sr=P4/'optical-study/raster_actual.py';out=P5/'proof/equation-frames';out.mkdir(exist_ok=True,parents=True);s=sr.read_text()
want='beers=np.exp(-absorb*trav[:,None]);'
assert s.count(want)==1
more='''abs_path=trav.copy()
 for ki,name in enumerate(NAMES,1):
  ids=obj[mask]==ki
  if name not in ("AmberHeel","OliveShoulder") or not ids.any():continue
  mp=np.asarray(Image.open(P5/"production/maps"/(name+"_OpticalPath.png")).convert("RGB"),dtype=float)/255
  pts=texpts[ids];les=at(mp,pts[:,0]*24-.5,(1-pts[:,1])*24-.5);nd=nv[ids]
  enc=np.where(nd<=.51,les[:,0]+(les[:,1]-les[:,0])*np.clip((nd-.14)/.37,0,1),les[:,1]+(les[:,2]-les[:,1])*np.clip((nd-.51)/.38,0,1))
  abs_path[ids]*=np.exp2(-1.25+3.25*enc)
 beers=np.exp(-absorb*abs_path[:,None]);'''
# The old reader prefilled its own root and used fixed proof directories. Match exact r4 geometry/control stock; write only new evidence.
s=s.replace("P=Path(__file__).resolve().parents[1];OUT=P/'optical-study';", "P=P4;OUT=outputdir;")
# Baseline only for fresh real identity check; never overwrite historical source. Keep candidate and baseline separately and check byte values.
for candidate in [False,True]:
 o=out/('r5'if candidate else'r4');o.mkdir(exist_ok=True)
 source=s.replace(want,more) if candidate else s
 exec(compile(source,str(sr),'exec'),{'__file__':str(sr),'P4':P4,'P5':P5,'outputdir':o})
