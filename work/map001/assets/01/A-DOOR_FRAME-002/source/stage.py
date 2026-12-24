"""Stage a new original native receiver without replacing an existing catalogue or map (optional different nested mount)."""
from pathlib import Path
import sys,shutil
src=Path(__file__).resolve().parent;p=Path(sys.argv[1]);assert not p.exists(),'destination already exists';p.mkdir(parents=True)
base='assets/map001/architecture/A-DOOR_FRAME-002';target=sys.argv[2].strip('/') if len(sys.argv)>2 else base;assert '..' not in Path(target).parts and target
shutil.copytree(src/'native',p/target);shutil.copyfile(src/'project.fixture',p/'project.godot')
for n in ('qa.gd','qa_channels.gd','qa_tangents.gd'):
 # Only the test harness absolute entry reference changes for a relocation. Shipped native files (including original import settings) are copied byte-for-byte.
 text=(src/n).read_text();(p/n).write_text(text.replace('res://'+base,'res://'+target))
