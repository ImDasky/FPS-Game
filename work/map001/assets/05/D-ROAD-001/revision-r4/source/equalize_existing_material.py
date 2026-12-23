from pathlib import Path
import bpy,json,hashlib
p=Path(__file__).resolve().parents[1];f=p/'source/D-ROAD-001-Editable.blend';bpy.ops.wm.open_mainfile(filepath=str(f));obj=bpy.data.objects['Road_Near'];m=obj.data.materials[1];changed=0
for n in m.node_tree.nodes:
 if n.bl_idname=='ShaderNodeNormalMap':assert abs(n.inputs['Strength'].default_value-.25)<1e-6;n.inputs['Strength'].default_value=.75;changed+=1
assert changed==1
bpy.ops.wm.save_as_mainfile(filepath=str(f));(p/'evidence/material-equalization.json').write_text(json.dumps({'mesh_hashes':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (p/'production').glob('*.glb')},'only_change':'one authored detail normal factor .25 to .75, underlying PBR now equal across both roles; raw position/normal/UV/tangent and grade unchanged','scope':'actual rendered .75 control scoped visual90, final source reopen/render and native receiving pending; extreme grazing pits and small local physical patch explicitly not full-road displacement'},indent=2))
