from pathlib import Path
import hashlib,json,sys
H=Path(sys.argv[1]);D=Path(__file__).resolve().parents[1];rows=[]
for i in [3,4,5]:
 for p in sorted(q for q in (H/f'assets/map001/architecture/A-BALCONY-00{i}').rglob('*.obj.import') if q.parent.name.endswith('R11')):
  b=p.read_bytes();s=b.decode();assert 'force_disable_mesh_compression=false'in s;a=s.replace('force_disable_mesh_compression=false','force_disable_mesh_compression=true').encode();p.write_bytes(a);rows.append({'path':str(p.relative_to(H)),'old_sha':hashlib.sha256(b).hexdigest(),'old_exact':s,'new_sha':hashlib.sha256(a).hexdigest()})
(D/'checks/r11-explicit-native-importer.json').write_text(json.dumps(rows,indent=2)+'\n')
