@tool
extends Node3D
## Fictional Burnet Court fence: shared imported meshes, independent posts, no operable gate.
const COAT:=preload("MAT_URB_CharcoalGripEnamel_005.tres")
const ZINC:=preload("res://MAT_URB_Zinc_Weathered_001.tres")
const PICKETS:=[preload("Pickets-Near.obj"),preload("Pickets-Far.obj")]
const RAILS:=[preload("PiercedRails-Near.obj"),preload("PiercedRails-Far.obj")]
const POSTS:=[preload("IndependentPost-Near.obj"),preload("IndependentPost-Far.obj")]
const SHOE:=[preload("ShoePins-Near.obj"),preload("ShoePins-Far.obj")]
@export var start_post:=true
@export var end_post:=true
@export var include_span:=true
@export var physical_collision:=true
@export var show_pickets:=true
@export var start_post_seat_m:=0.
@export var end_post_seat_m:=0.
static var collisions:Dictionary={}
func tier(where:Node3D,id:String,mesh_:Mesh,material_:Material,lod:int)->void:
    var part:=MeshInstance3D.new();part.name=id;part.mesh=mesh_;part.material_override=material_;part.visibility_range_begin=0. if lod==0 else 17.;part.visibility_range_end=17. if lod==0 else 88.;where.add_child(part)
func proxy(body:StaticBody3D,id:String,at:Vector3,size:Vector3)->void:
    if not collisions.has(size):
        var sh:=BoxShape3D.new();sh.size=size;collisions[size]=sh
    var t:=CollisionShape3D.new();t.name=id;t.position=at;t.shape=collisions[size];body.add_child(t)
func makepost(nm:String,x:float,seat:float)->void:
    var post:=Node3D.new();post.name=nm;post.position=Vector3(x,seat,0);add_child(post)
    for i:int in 2:
        var child:=Node3D.new();child.name="Near" if i==0 else "Far";post.add_child(child);tier(child,"Body",POSTS[i],COAT,i);tier(child,"ShoePins",SHOE[i],ZINC,i)
    if physical_collision:
        var b:=StaticBody3D.new();b.collision_layer=1;b.collision_mask=0;b.name="StaticOriginalFictionalPost";post.add_child(b)
        proxy(b,"Foot",Vector3(0,.007,0),Vector3(.112,.014,.096));proxy(b,"Stem",Vector3(0,.556,0),Vector3(.064,1.084,.064))
func _ready()->void:
    if include_span:
        var s:=Node3D.new();s.name="Span";add_child(s)
        for i:int in 2:
            var ca:=Node3D.new();ca.name="Near" if i==0 else "Far";s.add_child(ca)
            tier(ca,"PiercedRails",RAILS[i],COAT,i)
            if show_pickets:tier(ca,"Reeds",PICKETS[i],COAT,i)
        if physical_collision:
            var b:=StaticBody3D.new();b.collision_layer=1;b.collision_mask=0;b.name="NarrowStaticParts";s.add_child(b)
            proxy(b,"LowerRail",Vector3(1,.260,0),Vector3(1.936,.031,.039))
            proxy(b,"UpperRail",Vector3(1,.817,0),Vector3(1.936,.033,.039))
            if show_pickets:
                for j:int in 13:
                    var x:=lerpf(.146,1.854,float(j)/12.);var cap:=1.016+.086*(1.-pow(absf((x-1.)/.97),1.72))
                    proxy(b,"Reed"+str(j+1),Vector3(x,(.13+cap)*.5,0),Vector3(.0171,cap-.13,.0098))
    if start_post:makepost("PostA",0.,start_post_seat_m)
    if end_post:makepost("PostB",2.,end_post_seat_m)
