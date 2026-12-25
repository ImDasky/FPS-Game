@tool
extends Node3D
## Assign the *instance's* source UV phase only. The prior A-INT-003 original global resource stays untouched.
## No texture tiling, source pixels, diffuse/normal/roughness settings or geometry replaced.
func _ready()->void:
 var front_u:float=(.473+.027*PI/2.+.123+.50)/2.
 var back_u:float=(.344+.006*PI/2.-.006+.50)/2.
 for lv in ['Near','Far']:
  for namex in ['FrontBoard','RearBoard','NicheLiner','ClosedBack']:
   var mi:MeshInstance3D=get_node('Outgoing/'+lv+'/'+namex)
   var dup:Mesh=mi.mesh.duplicate(true);dup.set('scan_phase',Vector2(back_u if namex=='RearBoard' else front_u,0))
   mi.mesh=dup
