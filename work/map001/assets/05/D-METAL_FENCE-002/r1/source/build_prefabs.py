"""Create native, inspectable Lydford Godot prefab + detachable end post + ground support test. The shared road grade and stock materials are external, never silently synthesized."""
from form_lydford import *
import argparse
def gr(x):return ', '.join(('%.7f'%q).rstrip('0').rstrip('.')if abs(q)>1e-10 else'0'for q in x)
def ass(out):
 out.mkdir(exist_ok=True,parents=True)
 (out/'lydford_material_lod.gd').write_text('''@tool
extends Node3D
@export var terminal_only:=false
const POWDER=preload("res://assets/map001/architecture/A-DOOR_FRAME-002/material/MAT_Frame_Powder.tres")
const ZINC=preload("res://MAT_URB_Zinc_Weathered_001.tres")
func descendants(root_node:Node)->Array[MeshInstance3D]:
    var arr:Array[MeshInstance3D]=[]
    for c in root_node.get_children():
        if c is MeshInstance3D:arr.append(c)
        arr.append_array(descendants(c))
    return arr
func _ready()->void:
    var pairs={}
    for i in 2:
        var layer=$Near if i==0 else $Far
        var span=layer.find_child("Span",true,false)
        if span==null:push_error("D-METAL_FENCE-002 missing original span");return
        if terminal_only:
            if Engine.is_editor_hint():span.visible=false
            else:
                span.get_parent().remove_child(span);span.free()
        for m in descendants(layer):
            if m.mesh.get_surface_count()!=1:push_error("D-METAL_FENCE-002 unexpected source surface");return
            var native_mat=m.mesh.surface_get_material(0)
            if not native_mat or not native_mat.resource_name in ["Powder","Zinc"]:push_error("Lydford source material not recognized");return
            m.material_override=ZINC if native_mat.resource_name=="Zinc" else POWDER
            if i==0:m.visibility_range_begin=0;m.visibility_range_end=12.
            else:m.visibility_range_begin=12.;m.visibility_range_end=110.
            # Zero interval overlap: both tiers test the identical merged bounds in their shared local basis.
            m.visibility_range_begin_margin=0.;m.visibility_range_end_margin=0.
            var k=String(m.name)
            if not pairs.has(k):pairs[k]=[]
            pairs[k].append(m)
    for k in pairs:
        var p=pairs[k]
        if p.size()!=2:push_error("Unpaired Lydford LOD "+k);return
        var box:AABB=p[0].mesh.get_aabb().merge(p[1].mesh.get_aabb())
        p[0].custom_aabb=box;p[1].custom_aabb=box
''')
 shapes={'Blade':((.0759,1.215,.02255),(.0,(.137+1.352)*.5,(-.01895+.00360)*.5)),'Rail':((1.928,.0547,.0297),(1,0,-.0338)),'PostShell':((.072,1.376,.066),(0,.698,-.023)),'RainCap':((.0771,.0112,.0711),(0,1.3826,-.023)),'Foot':((.162,.010,.124),(0,.005,-.023))}
 for terminal,name in[(False,'PF_URB_Lydford_Court_2m'),(True,'PF_URB_Lydford_Court_EndPost')]:
  a=['[gd_scene load_steps='+('7'if terminal else '9')+' format=3]','','[ext_resource type="PackedScene" path="res://lydford/LydfordCourt-Near.glb" id="near"]','[ext_resource type="PackedScene" path="res://lydford/LydfordCourt-Far.glb" id="far"]','[ext_resource type="Script" path="res://lydford/lydford_material_lod.gd" id="script"]']
  for k,(dim,_) in shapes.items():
   if terminal and k in ['Blade','Rail']:continue
   a+=['','[sub_resource type="BoxShape3D" id="'+k+'"]','size = Vector3('+gr(dim)+')']
  a+=['','[node name="'+('LydfordDetachableEndPost'if terminal else'LydfordCourt2m')+'" type="Node3D"]','script = ExtResource("script")','terminal_only = '+('true'if terminal else'false'),'','[node name="Near" parent="." instance=ExtResource("near")]','','[node name="Far" parent="." instance=ExtResource("far")]','','[node name="PostCollision" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 0']
  def body(body,shape,pos,tag):return ['','[node name="'+tag+'" type="CollisionShape3D" parent="'+body+'"]','position = Vector3('+gr(pos)+')','shape = SubResource("'+shape+'")']
  for k in ['PostShell','RainCap','Foot']:a+=body('PostCollision',k,shapes[k][1],k)
  if not terminal:
   a+=['','[node name="StaticDecorativeSpan" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 0']
   for i,c in enumerate(CENTRES):_,y,z=shapes['Blade'][1];a+=body('StaticDecorativeSpan','Blade',(c,y,z),'Blade%02d'%(i+1))
   for i,y in enumerate((.286,1.173)):x,_,z=shapes['Rail'][1];a+=body('StaticDecorativeSpan','Rail',(x,y,z),'BackCarrier%d'%(i+1))
  a+=['','[node name="OwnedPostSnap" type="Marker3D" parent="."]','position = Vector3(0,0,0)']
  if not terminal:a+=['','[node name="NextPostSnap" type="Marker3D" parent="."]','position = Vector3(2,0,0)']
  (out/(name+'.tscn')).write_text('\n'.join(a)+'\n')
 s=['[gd_scene load_steps=4 format=3]','','[ext_resource type="PackedScene" path="res://threshold/D-SIDEWALK-003.tscn" id="paving"]','[ext_resource type="PackedScene" path="res://lydford/PF_URB_Lydford_Court_2m.tscn" id="panel"]','[ext_resource type="PackedScene" path="res://lydford/PF_URB_Lydford_Court_EndPost.tscn" id="end"]','','[node name="LydfordCourtThreeSpans" type="Node3D"]']
 for i in range(2):s+=['','[node name="OriginalThreshold%d" parent="." instance=ExtResource("paving")]'%i,'position = Vector3(0, 0, '+str(-4*i)+')']
 for i in range(4):s+=['','[node name="'+('Terminal'if i==3 else'Lydford%d'%i)+'" parent="." instance=ExtResource("'+('end'if i==3 else'panel')+'")]','position = Vector3('+gr([1.655,.100,-.45-2*i])+')','rotation = Vector3(0, 1.57079632679, 0)']
 (out/'PF_Map001_Lydford_ThreeBay_Garden.tscn').write_text('\n'.join(s)+'\n')
if __name__=='__main__':a=argparse.ArgumentParser();a.add_argument('--out',required=True,type=Path);ass(a.parse_args().out)
