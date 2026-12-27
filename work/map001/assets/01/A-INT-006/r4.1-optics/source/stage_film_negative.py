"""Install only the negative-control source copies in a disposable already-staged test project. Not production dependencies."""
from pathlib import Path
import sys,hashlib,shutil
r,d,n,h=map(Path,sys.argv[1:5]);c=h/'controls';c.mkdir(exist_ok=False)
for lod in ['','_LOD1']:
 name='SM_URB_PolishedMirrorFrontSheet'+lod+'_006.obj';dest='res://controls/'+name;canon='res://assets/map001/architecture/A-INT-006/'+name;p=d/'native'/(name+'.import');text=p.read_text().replace(hashlib.md5(canon.encode()).hexdigest(),hashlib.md5(dest.encode()).hexdigest()).replace(canon,dest);(c/(name+'.import')).write_text(text);shutil.copy2(r/'native'/name,c/name)
shutil.copy2(n/'fixtures/verify_imported_film.gd',h/'verify_imported_film.gd')
