"""Overlay optimized physical Near casting and engine resource on top of a staged R1 receiver. Old source
is not overwritten; an independently staged host may hard-link the R1 OBJ. Replace the staged link atomically."""
from pathlib import Path
import shutil,sys
r,host=map(Path,sys.argv[1:]);d=host/'assets/map001/architecture/A-WALL-007'
for p in (r/'native').iterdir():
 dst=d/p.name;part=dst.with_suffix(dst.suffix+'.install_tmp');shutil.copyfile(p,part);part.replace(dst)
for p in (r/'fixtures').iterdir():shutil.copyfile(p,host/p.name)
