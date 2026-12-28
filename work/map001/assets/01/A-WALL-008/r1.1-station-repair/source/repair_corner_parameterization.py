"""R1 first trial bent interior grid lines toward every rounded corner. Tight chip stations then inverted
orientation in 27 Near/12 Far directed edges of the open walking stone. Preserve chips and original
stock; confine the Coons edge offset to the actual plan corners and transform normals through the true
physical chip Jacobian. Avoid a false repair that merely disables culling or relaxes the QA tolerances."""
from pathlib import Path
import sys,hashlib
src,stock,dst=map(Path,sys.argv[1:]);s=src.read_text()
old='xa=l+off+dx;xb=r-off-dx;xo=xa+(xb-xa)*u;clip=cutn(s,xo,zo)[0];return xo,zo-clip,zo'
assert s.count(old)==1
s=s.replace(old,'''# Rounded plan corners move only their immediate neighboring edge stiles, not every stone row.
  x0=l+(r-l)*u;edge=.055+2*rad;dl=1-ease((x0-l)/edge);dr=1-ease((r-x0)/edge)
  xo=x0+(off+dx)*(dl-dr);clip=cutn(s,xo,zo)[0];return xo,zo-clip,zo''')
old='e=.00010;return norm((-(top(s,x+e,z)-top(s,x-e,z))/(2*e),1,-(top(s,x,z+e)-top(s,x,z-e))/(2*e)))'
assert s.count(old)==1
s=s.replace(old,'''e=.0001;dx=(top(s,x+e,z)-top(s,x-e,z))/(2*e);dz=(top(s,x,z+e)-top(s,x,z-e))/(2*e)
 cx=(cutn(s,x+e,z)[0]-cutn(s,x-e,z)[0])/(2*e);cz=(cutn(s,x,z+e)[0]-cutn(s,x,z-e)[0])/(2*e)
 return norm((-dx*(1-cz)-dz*cx,1-cz,-dz))''').replace("'revision':'r1'","'revision':'r1.1-corner-local'")
# Same retained source, not a wholesale reauthoring. Store provenance instead of overwriting the initial file.
import json
(dst/'checks/repair-recipe.json').write_text(json.dumps({'immutable_R1_source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'correction':'Confine rounded footprint grid offset to real local corners; evaluate transformed normals in true chip-space. R1 source and output remain distinct.'},indent=2)+'\n')
sys.argv=[str(src),str(stock),str(dst)];exec(compile(s,str(src),'exec'),{'__name__':'__main__'})
