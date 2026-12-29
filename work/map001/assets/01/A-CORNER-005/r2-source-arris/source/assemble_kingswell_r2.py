"""Native R2 only replaces selected brick and mortar meshes. Collision, materials and original fixture camera transforms exact."""
from pathlib import Path
import shutil,sys,json,hashlib
D=Path(__file__).resolve().parents[1];P=D.parent/'r1.1-soldier-depth';R=D.parent/'r1-kingswell';H=Path(sys.argv[1]);N=D/'native';F=D/'fixtures'
r=json.loads((N/'source-dimensions.json').read_text());old='res://assets/map001/architecture/A-CORNER-005/Kingswell/';prior='res://assets/map001/architecture/A-CORNER-005/KingswellR11/';new='res://assets/map001/architecture/A-CORNER-005/KingswellR2/'
s=(P/'native/PF_URB_KingswellConvexBondCorner_R11_005.tscn').read_text()
for role in ('BrickNear','BrickFar','Mortar'):
 f=r['roles'][role]['file'];s=s.replace((old if role=='Mortar' else prior)+f,new+f)
pf='PF_URB_KingswellConvexBondCorner_R2_005.tscn';(N/pf).write_text(s)
s=(P/'fixtures/PF_KingswellR11ActualReceivingAssembly_005.tscn').read_text().replace(prior+'PF_URB_KingswellConvexBondCorner_R11_005.tscn',new+pf)
f='PF_KingswellR2ActualReceivingAssembly_005.tscn';(F/f).write_text(s)
out=H/'assets/map001/architecture/A-CORNER-005/KingswellR2';out.mkdir(exist_ok=True,parents=True)
for p in N.iterdir():
 if p.suffix in ['.obj','.tscn','.import']:shutil.copy2(p,out/p.name)
shutil.copy2(F/f,H/f);shutil.copy2(N/'source-dimensions.json',H/'kingswell-r2-expected.json')
print(pf,f)
