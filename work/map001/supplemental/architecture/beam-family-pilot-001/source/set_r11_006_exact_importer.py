from pathlib import Path
import json,hashlib,sys
H=Path(sys.argv[1]);D=Path(__file__).resolve().parents[1];r=[]
for p in sorted((H/'assets/map001/architecture/A-COLUMN_BEAM-006/KestrelfordOpenFlangeSpanR11').glob('*.obj.import')):
 b=p.read_bytes();s=b.decode();assert 'force_disable_mesh_compression=false'in s;a=s.replace('force_disable_mesh_compression=false','force_disable_mesh_compression=true').encode();p.write_bytes(a);r.append({'path':str(p.relative_to(H)),'old_sha':hashlib.sha256(b).hexdigest(),'old_exact_sidecar':s,'new_sha':hashlib.sha256(a).hexdigest()})
(D/'checks/r11-006-explicit-importer.json').write_text(json.dumps(r,indent=2)+'\n')
