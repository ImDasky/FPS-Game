from pathlib import Path
import hashlib,json,sys
H=Path(sys.argv[1]);D=Path(__file__).resolve().parents[1];r=[]
for i in [4,5,6]:
 for p in sorted((H/f'assets/map001/architecture/A-COLUMN_BEAM-00{i}').rglob('*.obj.import')):
  b=p.read_bytes();s=b.decode();assert 'force_disable_mesh_compression=false' in s
  a=s.replace('force_disable_mesh_compression=false','force_disable_mesh_compression=true').encode()
  p.write_bytes(a);r.append({'source':str(p.relative_to(H)),'old_sha256':hashlib.sha256(b).hexdigest(),'old_sidecar_text':s,'active_sha256':hashlib.sha256(a).hexdigest(),'reason':'Preserve actual millimetric source seat and modular end profiles; known original compressed source coordinate error.'})
(D/'checks/importer-explicit-no-compression.json').write_text(json.dumps(r,indent=2)+'\n')
