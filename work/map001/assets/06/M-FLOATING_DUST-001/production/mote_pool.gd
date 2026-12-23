extends Node3D
# Deterministic fictional ambient visual motes, no real dust physics, health or damage model.
const AMOUNT=24
const SEED=761090
const BOX=AABB(Vector3(-.60,0.,-.60),Vector3(1.2,1.8,1.2))
var emitter:MultiMeshInstance3D
var multi:MultiMesh
var slots:Array=[]
# Actual CPU state fed directly into the same MultiMesh setters; not framebuffer readback.
var drawn_cpu:Array=[]
var active=false
var owner_camera:Camera3D
var rng=RandomNumberGenerator.new()
func _ready():
 emitter=$VisualMotes
 multi=MultiMesh.new();multi.transform_format=MultiMesh.TRANSFORM_3D;multi.use_colors=true;multi.instance_count=AMOUNT;multi.visible_instance_count=0;multi.custom_aabb=BOX
 var q=QuadMesh.new();q.size=Vector2.ONE
 var tex=Image.create_empty(32,32,false,Image.FORMAT_RGBA8)
 for y in range(32):
  for x in range(32):
   var r=Vector2((float(x)+.5)/16.-1.,(float(y)+.5)/16.-1.).length();var a=pow(clampf(1.-r,0.,1.),1.8);tex.set_pixel(x,y,Color(1.,1.,1.,a))
 var mat=StandardMaterial3D.new();mat.albedo_texture=ImageTexture.create_from_image(tex);mat.vertex_color_use_as_albedo=true;mat.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA;mat.billboard_mode=BaseMaterial3D.BILLBOARD_ENABLED;mat.billboard_keep_scale=true;mat.albedo_color=Color(1.,.96,.88,1.);mat.roughness=1.0;mat.metallic=0.;q.material=mat
 multi.mesh=q;emitter.multimesh=multi;emitter.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;set_process(false)
func valid_config(amount:int,life:float)->bool:
 return amount>0 and amount<=AMOUNT and is_finite(life) and life>=6. and life<=10.
func make_slot(initial:bool)->Dictionary:
 var life=rng.randf_range(6.,10.);var age=rng.randf_range(0.,life) if initial else 0.
 return {"origin":Vector3(rng.randf_range(-.48,.48),rng.randf_range(.1,1.7),rng.randf_range(-.48,.48)),"life":life,"age":age,"size":rng.randf_range(.003,.008),"opacity":rng.randf_range(.08,.22),"phase":rng.randf_range(0.,TAU),"cycle":0}
func reset_pool():
 rng.seed=SEED;slots.clear();drawn_cpu.resize(AMOUNT)
 for i in AMOUNT:slots.append(make_slot(true));draw_slot(i)
func draw_slot(i:int):
 var s=slots[i];var a=s.age;var pos=s.origin+Vector3(.045*sin(.85*a+s.phase),.025*sin(.60*a+s.phase),.042*cos(.78*a+s.phase));var fade=smoothstep(0.,.8,a)*smoothstep(0.,.8,s.life-a);var opacity=clampf(s.opacity*fade,0.,.22);var xf=Transform3D(Basis().scaled(Vector3.ONE*s.size),pos);var col=Color(1.,.96,.88,opacity);drawn_cpu[i]=[xf,col];multi.set_instance_transform(i,xf);multi.set_instance_color(i,col)
func near_owner()->bool:
 return is_instance_valid(owner_camera) and get_viewport().get_camera_3d()==owner_camera and owner_camera.global_position.distance_to(global_position)<10.
func activate_owned(cam:Camera3D,owned:bool,allow_effects:bool)->bool:
 if not owned or not allow_effects:
  if active and cam==owner_camera:disable_effect()
  return false
 if not is_instance_valid(cam) or get_viewport().get_camera_3d()!=cam:return false
 if active and cam!=owner_camera:return false
 owner_camera=cam
 if not near_owner():return false
 reset_pool();active=true;multi.visible_instance_count=AMOUNT;set_process(true);return true
func disable_effect():
 active=false;multi.visible_instance_count=0;owner_camera=null;set_process(false)
func update_visibility():
 if not active:return
 if not is_instance_valid(owner_camera) or get_viewport().get_camera_3d()!=owner_camera:disable_effect();return
 if not near_owner():multi.visible_instance_count=0
 elif multi.visible_instance_count==0:reset_pool();multi.visible_instance_count=AMOUNT;set_process(true)
func _process(dt):tick(dt)
func tick(dt:float):
 if not active:return
 if not is_finite(dt) or dt<0. or dt>.25:disable_effect();return
 update_visibility()
 if multi.visible_instance_count==0:return
 for i in AMOUNT:
  var s=slots[i];s.age+=dt
  if s.age>=s.life:
   var age=fposmod(s.age,s.life);var cyc=s.cycle+1;s=make_slot(false);s.age=age;s.cycle=cyc;slots[i]=s
  draw_slot(i)
