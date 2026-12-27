from pathlib import Path
import json,re,sys,hashlib
root=Path(sys.argv[1]);host=Path(sys.argv[2]);d=host/'Map001/Materials/K-CONCRETE-003';p=root/'production';rows=[]
for b in sorted(d.glob('*.import')):
 # Sculpt height / raw intermediate normal are authoring inputs only; no duplication of runtime graphics state for them.
 t=b.read_text();src=t
 if b.name.endswith('.obj.import'):
  t=t.replace('generate_lods=true','generate_lods=false').replace('force_disable_mesh_compression=false','force_disable_mesh_compression=true')
 else:
  t=t.replace('detect_3d/compress_to=1','detect_3d/compress_to=0')
  if 'Relief16' not in b.name and 'NormalMicroGL' not in b.name:
   t=t.replace('mipmaps/generate=false','mipmaps/generate=true')
 (p/b.name).write_text(t);rows.append({'name':b.name,'original':hashlib.sha256(src.encode()).hexdigest(),'updated':hashlib.sha256(t.encode()).hexdigest()})
(root/'evidence'/'import-policy.json').write_text(json.dumps({'purpose':'Original clean imports worked but generated no mip levels. Preserve UV precision for tiny relief, keep declared native LODs explicit. Current standalone host only, no performance claim.','files':rows},indent=2)+'\n')

