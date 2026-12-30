from pathlib import Path
import hashlib,json,sys
H=Path(sys.argv[1]);D=Path(__file__).resolve().parents[1];rows=[]
for id in ['A-DOOR_FRAME-006','A-DOOR-007','A-DOOR-008']:
 for p in sorted((H/'assets/map001/architecture'/id).rglob('*.obj.import')):
  b=p.read_bytes();s=b.decode();assert 'force_disable_mesh_compression=false'in s;a=s.replace('force_disable_mesh_compression=false','force_disable_mesh_compression=true').encode();p.write_bytes(a);rows.append({'path':str(p.relative_to(H)),'old_sha':hashlib.sha256(b).hexdigest(),'old_exact':s,'new_sha':hashlib.sha256(a).hexdigest()})
(D/'checks/explicit-native-importer.json').write_text(json.dumps(rows,indent=2)+'\n')
