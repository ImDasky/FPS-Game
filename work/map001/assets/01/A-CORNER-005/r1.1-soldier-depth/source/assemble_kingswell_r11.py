from pathlib import Path
import sys,shutil,json,hashlib
D=Path(__file__).resolve().parents[1];R=D.parent/'r1-kingswell';H=Path(sys.argv[1]);N=D/'native';F=D/'fixtures'
old='res://assets/map001/architecture/A-CORNER-005/Kingswell/';new='res://assets/map001/architecture/A-CORNER-005/KingswellR11/'
j=json.loads((N/'source-dimensions.json').read_text())
s=(R/'native/PF_URB_KingswellConvexBondCorner_005.tscn').read_text()
for role in ['BrickNear','BrickFar']:
 f=j['roles'][role]['file'];s=s.replace(old+f,new+f)
pf='PF_URB_KingswellConvexBondCorner_R11_005.tscn';(N/pf).write_text(s)
s=(R/'fixtures/PF_KingswellActualReceivingAssembly_005.tscn').read_text().replace(old+'PF_URB_KingswellConvexBondCorner_005.tscn',new+pf)
f='PF_KingswellR11ActualReceivingAssembly_005.tscn';(F/f).write_text(s)
out=H/'assets/map001/architecture/A-CORNER-005/KingswellR11';out.mkdir(exist_ok=True,parents=True)
for p in N.iterdir():
 if p.suffix in ['.obj','.tscn','.import']:shutil.copy2(p,out/p.name)
shutil.copy2(F/f,H/f);shutil.copy2(N/'source-dimensions.json',H/'kingswell-r11-expected.json')
print(pf,f)
