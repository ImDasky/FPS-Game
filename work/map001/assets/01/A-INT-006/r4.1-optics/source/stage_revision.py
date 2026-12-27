"""Build composite R4.1 asset delta from adjacent, verified R4 native files and two optical overrides.
Since R4's collision is already a non-rendering coarse proxy, its closed glass contact, actual room recess,
and original 468 proxy triangles remain unchanged. The editable R1 pieces are never modified.
Usage: python stage_revision.py R1_FOLDER R4_FOLDER R41_FOLDER NEW_COMPOSITE_SOURCE_FOLDER"""
from pathlib import Path
import sys,shutil,hashlib,json
r,d,n,com=map(Path,sys.argv[1:5]);com.mkdir(parents=True,exist_ok=False)
for folder in ('native','fixtures'):(com/folder).mkdir()
for p in (d/'native').iterdir():
 if not p.is_file():continue
 shutil.copy2(p,com/'native'/p.name)
for p in (d/'fixtures').iterdir():
 if p.is_file():shutil.copy2(p,com/'fixtures'/p.name)
for suffix in ['','_LOD1']:
 nm='SM_URB_PolishedMirrorFrontSheet'+suffix+'_006.obj';shutil.copy2(n/'native'/nm,com/'native'/nm)
assert len(list((com/'native').glob('*.obj')))==6,'four R4 geometry/UV files and two R4.1 optical files required; other meshes still come directly from verified R1'
