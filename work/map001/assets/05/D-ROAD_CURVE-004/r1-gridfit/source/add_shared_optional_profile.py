"""Use exact already-published shared Briarmere R2.1 source material parameters as an OPTIONAL compatible scene-wide local material profile, no donor replacement or global resource edits."""
import sys
from pathlib import Path
r=Path(sys.argv[1]);p=r/'production';f=p/'PF_Map001_Fenbarrow_Matched_Terminals.tscn';s=f.read_text()
s=s.replace('load_steps=5','load_steps=6').replace('[node name="FenbarrowDiagonalTurnTerminals" type="Node3D"]','[ext_resource type="Script" path="res://fenbarrow/optional_shared_neutral_profile.gd" id="local_profile"]\n\n[node name="FenbarrowDiagonalTurnTerminals" type="Node3D"]\nscript = ExtResource("local_profile")')
f.write_text(s)
(p/'optional_shared_neutral_profile.gd').write_text('''extends Node3D
@export var apply_shared_neutral_profile:bool=true
const PROFILE={
 "res://MAT_URB_Curb_Limestone.tres": preload("res://shared_briarmere_r21/BriarmereR2_Limestone.tres"),
 "res://MAT_URB_Sidewalk_ConcreteShared.tres": preload("res://shared_briarmere_r21/BriarmereR2_CastSlab.tres"),
 "res://MAT_URB_Curb_Joint.tres": preload("res://shared_briarmere_r21/BriarmereR2_CurbJoint.tres"),
 "res://MAT_URB_Sidewalk_Joint.tres": preload("res://shared_briarmere_r21/BriarmereR2_WalkJoint.tres"),
}
func _ready()->void:
 if not apply_shared_neutral_profile:return
 for node in [$Bend,$EntryNeighbor,$ExitNeighbor]:
  for m:MeshInstance3D in node.find_children("*","MeshInstance3D",true,false):
   for j in range(m.mesh.get_surface_count()):
    var old=m.get_surface_override_material(j)
    if old and PROFILE.has(old.resource_path):m.set_surface_override_material(j,PROFILE[old.resource_path])
''')
