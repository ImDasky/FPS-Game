from pathlib import Path
import bpy,sys,struct
from mathutils import Vector
p=Path(sys.argv[-2]);dest=Path(sys.argv[-1]);dest.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
for path in (p/'meshes').glob('*.obj'):
 bpy.ops.wm.obj_import(filepath=str(path),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False)
 ob=bpy.context.selected_objects[0];m=ob.data;m.calc_loop_triangles()
 with (dest/(path.stem+'.validation')).open('wb') as f:
  for t in m.loop_triangles:
   for li in t.loops:
    i=m.loops[li].vertex_index
    x,y,z=ob.matrix_world@m.vertices[i].co
    nx,ny,nz=(ob.matrix_world.to_3x3()@m.corner_normals[li].vector).normalized()
    # Imported Godot +Y up, Blender +Z up: convert the actual renderer-returned vectors back exactly.
    f.write(struct.pack('<6f',x,z,-y,nx,nz,-ny))
 bpy.data.objects.remove(ob,do_unlink=True)
