"""Clean shipping-only fixture: no authored JSON, recipe, editable .tres, runtime mesh-building script or
mesh caches are installed here. Reuses only verified own native material/import source and signed donor concrete."""
from pathlib import Path
import shutil,hashlib,sys,json
r,h,con,auth=map(Path,sys.argv[1:5]);assert not h.exists()
def cp(p,q,sha=None):
 if sha:assert hashlib.sha256(p.read_bytes()).hexdigest()==sha
 q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q)
S=h/'assets/map001/architecture/A-FLOOR-001';M=h/'assets/map001/shared/materials/RowanParquet';S.mkdir(parents=True)
for p in (r/'baked').iterdir():cp(p,S/p.name)
for p in (r/'material').iterdir():cp(p,M/p.name)
for p in (r/'material_imports').glob('*.import'):cp(p,M/p.name)
for e in json.loads((r/'stock/scan-provenance.json').read_text())['files']:
 if e['channel']!='Displacement':cp(r/'stock'/e['file'],M/e['file'],e['sha256'])
cp(con/'MAT_URB_Concrete_Cast_001.tres',h/'MAT_URB_Concrete_Cast_001.tres')
for p in (con/'textures').glob('*.png'):cp(p,h/'textures'/p.name)
fix=r/'fixtures/PF_URB_Rowan_Four_Seated_Bays_001.tscn';(h/'fixture').mkdir(exist_ok=True);(h/'fixture/four.tscn').write_text(fix.read_text().replace('PF_URB_Rowan_Parquet_Floor_2m_001.tscn','PF_URB_Rowan_Parquet_Baked_2m_001.tscn'))
for fn in ['verify_native.gd','benchmark_cold.gd']:cp(r/'fixtures'/fn,h/fn)
cp(auth/'project.godot',h/'project.godot');assert not list(h.glob('**/rowan_floor_mesh.gd')) and not list(h.glob('**/rowan_authored_fingers.json'))
