from pathlib import Path
import bpy,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parents[1];bpy.ops.wm.open_mainfile(filepath=str(p/'source/C-TABLE-001-Editable.blend'));col=bpy.data.collections['LOD0_EDITABLE_NEAR'];dg=bpy.context.evaluated_depsgraph_get();obj=list(col.objects);bvs={o.name:BVHTree.FromObject(o,dg) for o in obj};tops=[o for o in obj if o.name.startswith('Breadboard')];supports=[o for o in obj if 'leg' in o.name or 'apron' in o.name]
def rz(o,x,y,z,sign):
 inv=o.matrix_world.inverted();v=inv@Vector((x,y,z));d=inv.to_3x3()@Vector((0,0,sign));co,_,_,_=bvs[o.name].ray_cast(v,d,2);return None if co is None else (o.matrix_world@co).z
def above(x,y):
 vals=[rz(o,x,y,.60,1) for o in tops];return min(v for v in vals if v is not None)
rows=[]
for o in supports:
 # sample support center at actual geometric part; apron/leg top seat remains under solid top.
 x=sum(v.co.x for v in o.data.vertices)/len(o.data.vertices);y=sum(v.co.y for v in o.data.vertices)/len(o.data.vertices)
 up=rz(o,x,y,.9,-1);bottom=above(x,y);assert abs(up-.722)<1e-5 and abs(bottom-.719)<1e-5;rows.append({'part':o.name,'actual_support_top':up,'top_underside':bottom,'overlap_mm':(up-bottom)*1000,'wrong_top_raise_gap_mm':(bottom+.018-up)*1000})
for o in tops:o.location.z+=.018
bpy.context.view_layer.update()
for row,o in zip(rows,supports):
 x=sum(v.co.x for v in o.data.vertices)/len(o.data.vertices);y=sum(v.co.y for v in o.data.vertices)/len(o.data.vertices);v=above(x,y);assert abs((v-row['actual_support_top'])-.015)<1e-5
for o in tops:o.location.z-=.018
(p/'evidence/source-fit.json').write_text(json.dumps({'actual_source_seats':rows,'wrong_18mm_top_translation_test':'8 actual 15mm gaps','scope':'visual game prop geometry, no real structural function'},indent=2));print('8 actual support overlaps, 8 wrong gap controls')
