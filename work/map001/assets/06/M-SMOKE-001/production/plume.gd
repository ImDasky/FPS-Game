extends Node3D
const COUNT=18
const SEED=881307
const BOUNDS=AABB(Vector3(-.90,-.40,-.70),Vector3(1.80,2.20,1.40))
@export var reduced_effects:bool=false
@export var owner_camera:Camera3D
var mm:MultiMesh
var material:StandardMaterial3D
var slots:Array[Dictionary]=[]
var records:Array[Dictionary]=[]
var active:bool=false
var seeded:bool=false
var rng=RandomNumberGenerator.new()
func _ready():
 material=StandardMaterial3D.new();material.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA;material.billboard_mode=BaseMaterial3D.BILLBOARD_ENABLED;material.billboard_keep_scale=true;material.albedo_texture=preload("res://textures/TEX_URB_MaintenancePlume_001.png");material.roughness=1.;material.metallic=0.;material.vertex_color_use_as_albedo=true
 var q=QuadMesh.new();q.size=Vector2.ONE;q.material=material
 mm=MultiMesh.new();mm.transform_format=MultiMesh.TRANSFORM_3D;mm.use_colors=true;mm.mesh=q;mm.instance_count=COUNT;mm.visible_instance_count=0;mm.custom_aabb=BOUNDS
 $Visual.multimesh=mm;$Visual.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
func slot(i:int,stagger:bool)->Dictionary:
 var life=rng.randf_range(3.5,5.5)
 return {"id":i,"age":life*float(i)/COUNT if stagger else 0.,"life":life,"phase":rng.randf_range(0.,TAU),"drift":rng.randf_range(.10,.28),"side":rng.randf_range(-.10,.10),"rise":rng.randf_range(.85,1.20),"extra":rng.randf_range(0.,.08),"alpha":rng.randf_range(.045,.09),"ix":rng.randf_range(-.025,.025),"iz":rng.randf_range(-.025,.025)}
func reset_seed():
 rng.seed=SEED;slots.clear()
 for i in COUNT:slots.append(slot(i,true))
 seeded=true
func valid_owner()->bool:
 return owner_camera!=null and is_instance_valid(owner_camera) and owner_camera.is_current() and get_viewport().get_camera_3d()==owner_camera and global_position.distance_to(owner_camera.global_position)<14. and not reduced_effects
func step(dt:float):
 if not is_finite(dt) or dt<0.:return
 if not valid_owner():
  active=false;seeded=false;records.clear();mm.visible_instance_count=0;return
 if not seeded:reset_seed()
 active=true
 dt=minf(.25,dt);records.clear()
 for i in COUNT:
  var s=slots[i];s.age+=dt
  if s.age>=s.life:s=slot(i,false);slots[i]=s
  var u=clampf(s.age/s.life,0.,1.);var diameter=.10+(.38+s.extra)*smoothstep(0.,1.,u)
  var center=Vector3(s.ix+s.drift*u+.11*u*sin(TAU*u+s.phase),.08+s.rise*u,s.iz+s.side*u+.10*u*cos(TAU*u+s.phase))
  var opacity=s.alpha*smoothstep(0.,.16,u)*(1.-smoothstep(.55,1.,u));var transform=Transform3D(Basis.IDENTITY.scaled(Vector3.ONE*diameter),center);var tint=Color(.58,.61,.62,opacity)
  records.append({"id":s.id,"u":u,"diameter":diameter,"center":center,"alpha":opacity,"xf":transform,"color":tint,"dist":to_global(center).distance_squared_to(owner_camera.global_position)})
 records.sort_custom(func(a,b):return a.dist>b.dist if not is_equal_approx(a.dist,b.dist) else a.id<b.id)
 for i in COUNT:mm.set_instance_transform(i,records[i].xf);mm.set_instance_color(i,records[i].color)
 mm.visible_instance_count=COUNT
func _process(dt:float):step(dt)
