"""Apply Beryl's authored portable import profile in Godot project folder, if auto-registering moved source. Requires an initial editor import. No game edits."""
from pathlib import Path
import sys
p=Path(sys.argv[1]);check=Path(sys.argv[2]) if len(sys.argv)>2 else None
for name in ['Beryl_AlloyBase.png','Beryl_GLMicro.png','Beryl_PackedORM.png']:
 q=p/(name+'.import');s=q.read_text().replace('mipmaps/generate=false','mipmaps/generate=true').replace('detect_3d/compress_to=1','detect_3d/compress_to=0')
 q.write_text(s)
 if check: (check/q.name).write_text(s)
for name in p.glob('SM_URB_Beryl_*.obj.import'):
 s=name.read_text().replace('generate_lods=true','generate_lods=false').replace('force_disable_mesh_compression=false','force_disable_mesh_compression=true')
 name.write_text(s)
 if check:(check/name.name).write_text(s)
