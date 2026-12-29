"""Same original actual editable scene, replace only front sheet mesh data with exact revised normals."""
from pathlib import Path
import os,sys,bpy
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();P=Path(os.environ.get('KINSL_NATIVE_PROJECT',str(R.parent/'brookmere/production'))).resolve();A=P/'Map001/Props/B-TRASH_CAN_DUMPSTER-006'
obs=[q for q in bpy.data.objects if q.type=='MESH'];assert len(obs)==9 and sum(len(q.data.polygons)for q in obs)==15552
front=[q for q in obs if q.name.startswith('Continuously_Punched_D_Curved_Front_Skin')];assert len(front)==1;front=front[0];oldmat=front.data.materials[0]
old=set(bpy.data.objects);bpy.ops.wm.obj_import(filepath=str(A/'revisions/r1_1/meshes/SM_Kinsley_paint_Near.obj'),forward_axis='NEGATIVE_Z',up_axis='Y')
new=[q for q in set(bpy.data.objects)-old if q.type=='MESH'];q=[q for q in new if q.name.startswith('Continuously_Punched_D_Curved_Front_Skin')];assert len(q)==1;mesh=q[0].data
assert len(mesh.polygons)==len(front.data.polygons)and len(mesh.vertices)==len(front.data.vertices)
assert [tuple(v.co)for v in mesh.vertices]==[tuple(v.co)for v in front.data.vertices]
assert [tuple(p.vertices)for p in mesh.polygons]==[tuple(p.vertices)for p in front.data.polygons]
mesh.materials.clear();mesh.materials.append(oldmat);front.data=mesh
for o in new:bpy.data.objects.remove(o,do_unlink=True)
final=[q for q in bpy.data.objects if q.type=='MESH'];assert len(final)==9 and sum(len(q.data.polygons)for q in final)==15552
bpy.context.scene['scope']='Kinsley R1.1: only main curved sheet surface loop normals corrected, every actual geometry position and native collision unchanged.'
bpy.ops.wm.save_as_mainfile(filepath=str(P.parent/'Kinsley_Mews_Actual_Punched_Sheet_Normal_R1-1.blend'),compress=True,relative_remap=False)
print('KINSLEY_R11_ACTUAL_EDITABLE',len(final),sum(len(q.data.polygons)for q in final),flush=True)
