"""Build a native static cabinet-partition scene, separate hung/latched/forged finishes and true simplified contacts.
No gameplay system. Godot positive Y rotation sends +X to -Z; the isolated open installation uses -72°.
"""
from pathlib import Path
import sys,json
from form_leaf import P
r=Path(sys.argv[1]);r.mkdir(exist_ok=True,parents=True)
def fmt(v):return ','.join((f'{f:.7f}'.rstrip('0').rstrip('.') if f else '0') for f in v)
def ftext(n,s):(r/n).write_text(s.strip()+'\n')
def col(ne,names):
 a=[]
 for nm in names:
  V=[]
  for line in (r/('SM_URB_'+nm+'_LOD1_005.obj')).read_text().splitlines():
   sp=line.split()
   if sp[0]=='v':V.append(tuple(map(float,sp[1:])))
   if sp[0]=='f':
    ids=[int(i.split('/')[0])-1 for i in sp[1:]];a.extend([V[ids[0]],V[ids[2]],V[ids[1]]])
 ftext(ne,'[gd_resource type="ConcavePolygonShape3D" format=3]\n[resource]\nbackface_collision = false\ndata = PackedVector3Array('+','.join(fmt(x) for x in a)+')');return len(a)//3
shell=col('COL_URB_CabinetBackingAndPartition_005.tres',['BlindServicePartition','LinedServiceCabinet']);leaf=col('COL_URB_HungServiceSkinAndCup_005.tres',['FoldedServiceLeaf','PressedPickupCup'])
lines=['[gd_scene format=3]']
def ext(ty,url,id):lines.append('[ext_resource type="'+ty+'" path="'+url+'" id="'+id+'"]')
pre='res://assets/map001/architecture/A-DOOR_FRAME-002/material/'
ext('Material','res://MAT_URB_Plaster_Painted_001.tres','Plaster');ext('Material',pre+'MAT_Frame_Powder.tres','Coat');ext('Material','MAT_URB_CharcoalGripEnamel_005.tres','Journal')
# The smaller visible heads are charcoal-enamel finish whereas the leaf and housing retain the exact shared satin coating.
# The reusable coating's genuine low-amplitude micro-normal controls the darkened hardware; the tinted pigment and
# non-metallic coat are specific to this asset's small cup and pivot fittings. No albedo-only flat colour.
ftext('MAT_URB_CharcoalGripEnamel_005.tres','''[gd_resource type="StandardMaterial3D" format=3]
[ext_resource type="Texture2D" path="res://assets/map001/architecture/A-DOOR_FRAME-002/material/TEX_Frame_Powder_BaseColor.png" id="base"]
[ext_resource type="Texture2D" path="res://assets/map001/architecture/A-DOOR_FRAME-002/material/TEX_Frame_Powder_Roughness.png" id="rough"]
[ext_resource type="Texture2D" path="res://assets/map001/architecture/A-DOOR_FRAME-002/material/TEX_Frame_Powder_NormalGL.png" id="normal"]
[resource]
resource_name = "Original charcoal baked-enamel variation / 3 shared bonded-coating maps"
albedo_color = Color(0.51,0.54,0.52,1)
albedo_texture = ExtResource("base")
metallic = 0.0
metallic_specular = 0.52
roughness = 0.96
roughness_texture = ExtResource("rough")
roughness_texture_channel = 0
normal_enabled = true
normal_texture = ExtResource("normal")
normal_scale = 0.085
texture_filter = 5''')
ext('Shape3D','COL_URB_CabinetBackingAndPartition_005.tres','shell')
ext('Shape3D','COL_URB_HungServiceSkinAndCup_005.tres','leaf')
fixed=[('BlindServicePartition','Plaster'),('LinedServiceCabinet','Coat'),('FixedServiceHingeSeats','Coat'),('ServiceJournalPins','Journal')]
moving=[('FoldedServiceLeaf','Coat'),('PressedPickupCup','Journal'),('HungThreeKnuckleLeaves','Coat')]
for name,mat in fixed+moving:
 for tier,su in [('Near',''),('Far','_LOD1')]:ext('Mesh','SM_URB_'+name+su+'_005.obj',name+tier)
ext('Mesh','SM_URB_TwoRearHatStiffeners_005.obj','ribs')
lines+=['[node name="ServiceInspectionPartition005" type="Node3D"]','metadata/asset_id = "A-INT-005"','metadata/extent = Vector3(4,4,0.25)','metadata/use = "Static original interior service partition. Local +Z public. Pivot left socket, Y up. DoorHingePivot is a static editorial pose, no game interaction, wiring or circuitry."']
def make_tier(par,parts):
 for tier in ['Near','Far']:
  lines.append('[node name="'+tier+'" type="Node3D" parent="'+par+'"]')
  for n,m in parts:
   pt=tier if par=='.' else par+'/'+tier
   lines.extend(['[node name="'+n+'" type="MeshInstance3D" parent="'+pt+'"]','mesh = ExtResource("'+n+tier+'")','material_override = ExtResource("'+m+'")',('visibility_range_end = ' if tier=='Near' else 'visibility_range_begin = ')+'12.0'])
make_tier('.',fixed)
lines+=['[node name="StructuralContact" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 0','[node name="BackingAndLiner" type="CollisionShape3D" parent="StructuralContact"]','shape = ExtResource("shell")','[node name="DoorHingePivot" type="Node3D" parent="."]','position = Vector3('+fmt(P)+')','metadata/purpose = "Original two knuckles share the actual vertical pin axis; native child colliders follow any editorial static pose."']
make_tier('DoorHingePivot',moving)
lines+=['[node name="TwoRearHatStiffeners" type="MeshInstance3D" parent="DoorHingePivot"]','mesh = ExtResource("ribs")','material_override = ExtResource("Coat")','[node name="IndependentDoorContact" type="StaticBody3D" parent="DoorHingePivot"]','collision_layer = 1','collision_mask = 0','[node name="FoldedSkinAndGripBowl" type="CollisionShape3D" parent="DoorHingePivot/IndependentDoorContact"]','shape = ExtResource("leaf")']
ftext('PF_URB_ServiceInspectionPartition_005.tscn','\n'.join(lines));print(json.dumps({'asset':'A-INT-005','fixed_collision_faces':shell,'hung_leaf_collision_faces':leaf,'unique_native_meshes':15,'independent_world_space_pivot':P,'native_display_switch_m':12},indent=2))
