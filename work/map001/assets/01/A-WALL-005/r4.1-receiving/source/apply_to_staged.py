"""Install only the two genuine offline-baked Near resources and the three affirmed distance-filtering sidecars
in an isolated R4 receiver. Keep editable input, immutable shots, Far tier, collisions, slots and shaders intact."""
from pathlib import Path
import sys,shutil
delta,host=map(Path,sys.argv[1:3]); p=host/'assets/map001/architecture/A-WALL-005'; f=p/'PF_URB_Sablewick_Formed_Corner_Facade_005.tscn';txt=f.read_text()
for name in ['GlazedField','FormedListel']:
 nb='SM_URB_Sablewick'+name+'Charted_005.res';orig='SM_URB_Sablewick'+name+'_005.obj'
 b=delta/'native'/nb;shutil.copyfile(b,p/nb);shutil.copyfile(delta/'native'/(orig+'.import'),p/(orig+'.import'));assert txt.count(orig+'"')==1;txt=txt.replace(orig+'"',nb+'"')
(delta/'native'/f.name).write_text(txt);f.write_text(txt)
for s in (delta/'material').glob('*.import'):shutil.copyfile(s,p/'material'/s.name)
for s in (delta/'fixtures').iterdir():shutil.copyfile(s,host/s.name)
