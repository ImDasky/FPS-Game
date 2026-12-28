"""R4.2 candidate: lightmap scale only for 10 existing OBJ imports not using the two bespoke R4.1 chart meshes.
Primary textured output, collisions, scenes, editable shapes, registered photos and both custom R4.1 bakes untouched."""
from pathlib import Path
import sys,shutil
s,delta,h=map(Path,sys.argv[1:4]);dest=h/'assets/map001/architecture/A-WALL-005'
for p in sorted((s/'native').glob('*.obj.import')):
 if p.name in ['SM_URB_SablewickGlazedField_005.obj.import','SM_URB_SablewickFormedListel_005.obj.import']:continue
 target=.008 if '_LOD1' not in p.name else .014
 text=p.read_text().replace('generate_lightmap_uv2_texel_size=0.00024',f'generate_lightmap_uv2_texel_size={target}');assert text!=p.read_text();(delta/'native'/p.name).write_text(text);(dest/p.name).write_text(text)
for p in (delta/'fixtures').iterdir():shutil.copyfile(p,h/p.name)
