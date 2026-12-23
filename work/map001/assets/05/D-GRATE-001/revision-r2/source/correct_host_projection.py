from pathlib import Path
import bpy,json,hashlib
p=Path(__file__).resolve().parents[1];f=p/'source/D-GRATE-001-Editable-Host-and-Original-Metal.blend';bpy.ops.wm.open_mainfile(filepath=str(f));host=next(o for o in bpy.context.scene.objects if 'New 0.300' in o.name);m=host.data.materials[0];k=0
for n in m.node_tree.nodes:
 if n.bl_idname=='ShaderNodeTexImage':assert n.projection=='FLAT';n.projection='BOX';n.projection_blend=.20;k+=1
assert k==3
bpy.ops.wm.save_as_mainfile(filepath=str(f));(p/'evidence/projection-correction.json').write_text(json.dumps({'change':'three editable host texture projection nodes BOX .20; original donor metal nodes untouched; native world-triplanar unchanged','raw_meshes':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (p/'production').glob('*.glb')},'scope':'actual native art geometry/visual-only actor unchanged, no in-engine graphical parity'},indent=2))
