from pathlib import Path
import hashlib,json,sys
H=Path(sys.argv[1]);D=Path(__file__).resolve().parents[1];records=[]
for i in [3,4,5]:
 for p in sorted((H/f'assets/map001/architecture/A-DOOR_FRAME-00{i}').rglob('*.obj.import')):
  orig=p.read_bytes();s=orig.decode();assert 'force_disable_mesh_compression=false' in s
  after=s.replace('force_disable_mesh_compression=false','force_disable_mesh_compression=true').encode();p.write_bytes(after)
  records.append({'source':str(p.relative_to(H)),'old_sidecar_sha':hashlib.sha256(orig).hexdigest(),'old_sidecar_text':s,'active_sidecar_sha':hashlib.sha256(after).hexdigest(),'reason':'Thin authored mantle/contact planes preserve exact import, motivated by original Bramley source measured default compression failure.'})
(D/'checks/importer-explicit-no-compression.json').write_text(json.dumps(records,indent=2)+'\n')
