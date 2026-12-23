from pathlib import Path
import bpy,json,hashlib
p=Path(__file__).resolve().parents[1];f=p/'source/D-SIDEWALK-001-Editable.blend';bpy.ops.wm.open_mainfile(filepath=str(f));count=0
for m in bpy.data.materials:
 if m.use_nodes:
  for n in m.node_tree.nodes:
   if n.bl_idname=='ShaderNodeTexImage':assert n.projection=='FLAT';n.projection='BOX';n.projection_blend=.20;count+=1
assert count==6,count
bpy.ops.wm.save_as_mainfile(filepath=str(f));(p/'evidence/projection-correction.json').write_text(json.dumps({'changed_preview_nodes':count,'mesh_hashes':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (p/'production').glob('*.glb')},'actual_native_material':'unchanged existing world-triplanar .tres; editable Blender box mapping approximate, not native parity','scope':'only editable preview projection corrected; actual geometry UV/normal/tangent/collision and original texture files unchanged'},indent=2))
