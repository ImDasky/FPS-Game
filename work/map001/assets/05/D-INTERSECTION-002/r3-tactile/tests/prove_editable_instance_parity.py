import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector,Matrix
out=Path(sys.argv[-1]);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();records={}
for tier in ['Near','Far']:
 for role in ['CastLanding','HewnCurb','TactilePad']:
  stem=f'{tier} | {role}';base=bpy.data.objects[stem];verts=base.data.vertices
  for k in range(4):
   ob=bpy.data.objects[stem+(''if k==0 else f' Q{k+1}')];assert base.data==ob.data;ev=ob.evaluated_get(dg);rot=Matrix.Rotation(k*math.pi/2,4,'Z');err=max(((ev.matrix_world@v.co)-(rot@v.co)).length for v in verts);assert err<.000005,(ob.name,err)
   center=sum((ev.matrix_world@Vector(b)for b in ob.bound_box),Vector())/8;quadrant=(center.x>0,center.y>0);assert quadrant==[(True,False),(True,True),(False,True),(False,False)][k]
   records[ob.name]={'same_source_mesh':base.data.name,'evaluated_vertices':len(verts),'generated_vs_actual_world_m':err,'center_xy':list(center)[:2],'native_yaw_equivalence_degrees':k*90}
print('TRUE WORLD POSITIONS',len(records),'independent linked corner objects')
out.write_text(json.dumps(records,indent=2)+'\n')
