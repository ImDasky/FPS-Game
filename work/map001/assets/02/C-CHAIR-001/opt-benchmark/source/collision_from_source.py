from pathlib import Path
import bpy,bmesh,json
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'source'/'C-CHAIR-001-Editable.blend'))
far=bpy.data.collections['LOD1_EDITABLE_FAR']
names=['Front tapered leg 0.001','Front tapered leg 1.001','Rear continuous curved stile 0.001','Rear continuous curved stile 1.001','Sculpted solid saddle seat.001','Curved back crest rail.001','Fitted lower back rail.001']
solids=[]
for name in names:
 o=far.objects.get(name)
 if o is None:raise ValueError(name)
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.convex_hull(bm,input=list(bm.verts),use_existing_faces=False)
 # Only convex exterior vertices with linked faces; removed interior points are not collision hull vertices.
 result=bmesh.ops.convex_hull(bm,input=list(bm.verts),use_existing_faces=False)
 hull=[e for e in result['geom'] if isinstance(e,bmesh.types.BMVert)]
 if not hull: hull=[v for v in bm.verts if v.link_faces]
 pts=sorted(set(tuple(round(float(a),7) for a in (v.co.x,v.co.z,-v.co.y)) for v in hull))
 bm.free();assert len(pts)>=4
 solids.append({'piece':name,'points':pts})
lines=['[gd_scene load_steps=11 format=3]','','[ext_resource type="PackedScene" path="res://C-CHAIR-001-Near.glb" id="1"]','[ext_resource type="PackedScene" path="res://C-CHAIR-001-Far.glb" id="2"]','[ext_resource type="Script" path="res://chair_lod.gd" id="3"]','']
for i,s in enumerate(solids):
 lines += [f'[sub_resource type="ConvexPolygonShape3D" id="hull_{i}"]','points = PackedVector3Array('+', '.join(str(a) for p in s['points'] for a in p)+')','']
lines += ['[node name="CChair001" type="Node3D"]','script = ExtResource("3")','','[node name="Near" parent="." instance=ExtResource("1")]','','[node name="Far" parent="." instance=ExtResource("2")]','','[node name="ChairCollision" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 0','']
for i,s in enumerate(solids):lines += [f'[node name="Hull{i}" type="CollisionShape3D" parent="ChairCollision"]',f'shape = SubResource("hull_{i}")','']
(root/'production'/'C-CHAIR-001.tscn').write_text('\n'.join(lines))
(root/'evidence'/'collision.json').write_text(json.dumps({'method':'seven far source convex visual-shape proxies (four continuous legs, saddle, crest rail, lower back rail); no real-world structural or game movement claim. Small decorative splats/aprons/stretchers not separate colliders.','pieces':[{'name':p['piece'],'count':len(p['points'])} for p in solids]},indent=2))
