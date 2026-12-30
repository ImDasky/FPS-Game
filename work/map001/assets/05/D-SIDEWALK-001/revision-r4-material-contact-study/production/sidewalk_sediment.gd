extends Node3D
## Scope: actual cast sidewalk slab only. Same exact original StandardMaterial3D
## PBR settings plus linear vertex tint for contact sediment. Geometry, joints,
## recess, grate, curbs, collider, routes and LOD remain the originals.
const BASE=preload("res://MAT_URB_Sidewalk_ConcreteShared.tres")
const ART=preload("res://walk-surface-study/MAT_URB_CivicWalk_ExistingConcreteSediment.tres")
const FIELD=[0.2667, 0.4, 0.6, 0.2, 0.1333, 0.2, 0.2667, 0.3333, 0.2, 0.2, 0.2, 0.2, 0.2667, 0.2667, 0.2, 0.2667, 0.2667, 0.2, 0.3333, 0.5333, 0.4667, 0.3333, 0.2, 0.0667, 0.2, 0.3333, 0.6, 0.4667, 0.3333, 0.2667, 0.1333, 0.2, 0.2, 0.4667, 0.5333, 0.4667, 0.2, 0.2667, 0.2, 0.4, 0.5333, 0.4, 0.3333, 0.2, 0.3333, 0.2667, 0.3333, 0.4667, 0.6, 0.3333, 0.2, 0.2667, 0.2, 0.2, 0.2667, 0.5333, 0.2, 0.2667, 0.3333, 0.3333, 0.3333, 0.4667, 0.6667, 0.8667, 0.5333, 0.4, 0.1333, 0.4, 0.4, 0.3333, 0.2, 0.2, 0.2667, 0.2667, 0.1333, 0.3333, 0.2667, 0.2667, 0.2, 0.2667, 0.3333, 0.6667, 1.0, 0.9333, 0.4, 0.2667, 0.1333, 0.2667, 0.2, 0.2, 0.3333, 0.4, 0.2, 0.4667, 0.2, 0.2, 0.2, 0.4, 0.3333, 0.3333, 0.4, 0.6, 0.9333, 1.0, 0.5333, 0.2667, 0.2, 0.3333, 0.4, 0.3333, 0.6, 0.5333, 0.2, 0.2667, 0.3333, 0.2, 0.2, 0.4667, 0.6, 0.4667, 0.3333, 0.4667, 0.6, 0.5333, 0.3333, 0.2667, 0.2667, 0.3333, 0.4, 0.2, 0.4, 0.4, 0.2, 0.4, 0.2, 0.0667, 0.2667, 0.5333, 0.4667, 0.4, 0.2, 0.2, 0.2667, 0.2667, 0.4, 0.2667, 0.4, 0.3333, 0.4, 0.2667, 0.2, 0.2667, 0.2, 0.3333, 0.2, 0.2667, 0.2, 0.2, 0.5333, 0.4, 0.2, 0.2, 0.2, 0.3333, 0.4, 0.1333, 0.2667, 0.2, 0.0667, 0.2667, 0.2667, 0.2667, 0.1333, 0.3333, 0.2667, 0.2, 0.3333, 0.3333, 0.2667, 0.4667, 0.2667, 0.2667, 0.2667, 0.4, 0.4667, 0.2, 0.2, 0.2, 0.2, 0.2, 0.3333, 0.2667, 0.2, 0.3333, 0.3333, 0.2, 0.3333, 0.2667, 0.2667, 0.4667, 0.2667, 0.3333, 0.4667, 0.2667, 0.3333, 0.1333, 0.2667, 0.2, 0.3333, 0.3333, 0.4667, 0.2, 0.3333, 0.6667, 0.4667, 0.2667, 0.4667, 0.2667, 0.2, 0.2667, 0.2667, 0.3333, 0.2, 0.2, 0.4667, 0.2, 0.2, 0.2667, 0.2, 0.3333, 0.2, 0.4, 0.2667, 0.2, 0.2667, 0.2, 0.2, 0.1333, 0.1333, 0.3333, 0.3333, 0.4667, 0.2, 0.2, 0.2667, 0.3333, 0.3333, 0.4667, 0.2667, 0.4, 0.2, 0.3333, 0.2667, 0.2, 0.2667, 0.3333, 0.3333, 0.2, 0.3333, 0.4, 0.2667, 0.2667, 0.2, 0.2, 0.2667, 0.2667, 0.3333, 0.3333, 0.1333, 0.2667, 0.1333, 0.1333, 0.2667, 0.2, 0.2, 0.3333, 0.2667, 0.2, 0.2667, 0.4667, 0.2667, 0.2, 0.1333, 0.2, 0.4667, 0.2667, 0.3333, 0.2, 0.1333, 0.2, 0.2, 0.2667, 0.4667, 0.2667, 0.2, 0.1333, 0.2667, 0.3333, 0.5333, 0.4, 0.3333, 0.2667, 0.2, 0.2, 0.4, 0.1333, 0.2667, 0.3333, 0.2, 0.2667, 0.2, 0.2667, 0.4, 0.2667, 0.3333, 0.2667, 0.3333, 0.4, 0.4667, 0.4667, 0.2, 0.2667, 0.2667, 0.3333, 0.2667, 0.2667, 0.2667, 0.2667, 0.3333, 0.2, 0.4667, 0.2667, 0.3333, 0.3333, 0.2667, 0.2667, 0.2, 0.2, 0.2, 0.2, 0.2667, 0.4667, 0.3333, 0.4667, 0.3333, 0.3333, 0.2667, 0.3333, 0.4, 0.2, 0.5333, 0.5333, 0.3333, 0.3333, 0.2667, 0.2667, 0.3333, 0.2, 0.2667, 0.4, 0.3333, 0.3333, 0.2667, 0.3333, 0.2667, 0.2, 0.2667, 0.2, 0.2667, 0.1333, 0.4, 0.3333, 0.2, 0.2667, 0.1333, 0.1333, 0.4, 0.2, 0.0, 0.2667, 0.2, 0.4667, 0.4, 0.4, 0.2, 0.2, 0.4, 0.2667, 0.2, 0.2667, 0.2, 0.3333, 0.2667, 0.2, 0.2, 0.2, 0.2667, 0.2667, 0.2, 0.3333]
static func cell(i:int,j:int)->float:
 return FIELD[posmod(j,20)*20+posmod(i,20)]
static func affinity(x:float,z:float)->float:
 var u=x/1.4*20.-.5
 var v=-z/1.4*20.-.5
 var i=floori(u);var j=floori(v)
 return lerpf(lerpf(cell(i,j),cell(i+1,j),u-float(i)),lerpf(cell(i,j+1),cell(i+1,j+1),u-float(i)),v-float(j))
static func tint(p:Vector3)->Color:
 # Actual original slab joints each 2m and its curb-facing x=.2 boundary.
 # Dry contact sediment retained differently in sheltered edge and seam,
 # diminishing along the central foot-worn cast face. No random noise.
 var d=absf(p.z-roundf(p.z/2.)*2.)
 var ed=clampf((.24-absf(p.x-.2))/.24,0.,1.)
 var j=clampf((.22-d)/.22,0.,1.)
 var a=affinity(p.x,p.z)
 var deposition=clampf(.11*ed + (.10+.085*ed)*j + .10*a*(ed+j-ed*j),0.,.30)
 # No arbitrary vivid hue. Exact original microdetail and roughness intact.
 return Color(1.-deposition*.92,1.-deposition,1.-deposition*1.08,1.)
static func color_mesh(m:MeshInstance3D)->void:
 var old=m.mesh as ArrayMesh
 # Retain the real serialized compressed Godot source buffers. No
 # decode/re-encode of the normal/tangent data, vertex/index/UV bytes or
 # source auto-generated LOD index buffers is permitted. Add only color.
 var surfaces:Array=old.get("_surfaces")
 var surf:Dictionary=surfaces[0]
 var old_fmt:int=surf.format;var new_fmt=old_fmt|Mesh.ARRAY_FORMAT_COLOR
 var n:int=surf.vertex_count
 var old_stride=RenderingServer.mesh_surface_get_format_attribute_stride(old_fmt,n)
 var new_stride=RenderingServer.mesh_surface_get_format_attribute_stride(new_fmt,n)
 var color_off=RenderingServer.mesh_surface_get_format_offset(new_fmt,n,Mesh.ARRAY_COLOR)
 var before:PackedByteArray=surf.attribute_data
 assert(new_stride==old_stride+4 and color_off==0 and before.size()==old_stride*n)
 var attrs=PackedByteArray();attrs.resize(new_stride*n)
 var vertices:PackedVector3Array=old.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
 for i in range(n):
  var c=tint(m.global_transform*vertices[i])
  attrs[i*new_stride]=roundi(c.r*255.);attrs[i*new_stride+1]=roundi(c.g*255.)
  attrs[i*new_stride+2]=roundi(c.b*255.);attrs[i*new_stride+3]=255
  for j in range(old_stride):attrs[i*new_stride+4+j]=before[i*old_stride+j]
 surf.format=new_fmt;surf.attribute_data=attrs;surfaces[0]=surf
 var result=ArrayMesh.new()
 result.set("_surfaces",surfaces)
 m.mesh=result
 m.set_surface_override_material(0,ART)
func _ready()->void:
 for n in ["WalkBefore","WalkCenter"]:
  for tier in ["Near","Far"]:
   var meshes=get_node(n+"/"+tier).find_children("*","MeshInstance3D",true,false)
   assert(meshes.size()==1)
   var m=meshes[0] as MeshInstance3D
   assert(m.get_surface_override_material(0)==BASE)
   color_mesh(m)
 for tier in ["Near","Far"]:
  var m=get_node("GlenwickAfter/ActualGrilleReceiverVisuals/"+tier).find_child("ReceiverCastSlab*",true,false) as MeshInstance3D
  assert(m!=null and m.get_surface_override_material(0)==BASE)
  color_mesh(m)
