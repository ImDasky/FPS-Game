"""In an opened actual packed Fenwick R1.1 master, exchange only the Near enamel mesh for the verified true R1.2 curved-punch geometry. Keep original embedded scans and all other positions/materials intact."""
from pathlib import Path
import bpy,sys,json
s=Path(sys.argv[sys.argv.index('--')+1]).resolve();a=s/'production/Map001/Props/B-TRASH_CAN_DUMPSTER-002/meshes/SM_Fenwick_enamel_Near.obj'
old=next(o for o in bpy.data.objects if o.type=='MESH' and o.name=='SM_Fenwick_enamel_Near');m=old.data.materials[0];trans=old.matrix_world.copy();old_mesh=old.data;bpy.data.objects.remove(old,do_unlink=True)
if old_mesh.users==0:bpy.data.meshes.remove(old_mesh)
aa=set(bpy.data.objects);bpy.ops.wm.obj_import(filepath=str(a),forward_axis='NEGATIVE_Z',up_axis='Y');items=list(set(bpy.data.objects)-aa);assert len(items)==1;new=items[0];new.matrix_world=trans;new.data.materials.clear();new.data.materials.append(m)
for im in bpy.data.images:
 if im.source=='FILE':assert im.packed_file is not None,im.name
bpy.ops.wm.save_as_mainfile(filepath=str(s/'Fenwick_Source_R1-2_Punched.blend'),compress=True);print('FENWICK_REVISED_EDITABLE',new.name,len(new.data.polygons))
