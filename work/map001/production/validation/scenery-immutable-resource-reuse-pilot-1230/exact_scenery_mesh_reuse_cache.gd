extends RefCounted
## Detached proof candidate: only original inert scene families with immutable same-form resources.
## Source raw verification once per process; not a packed/exported runtime implementation.
const SOURCE_TOKEN = "79f1f2cd9b38605bb2fba7065d14135da57b837599aa40f68c666ab68f618579"
const SOURCE_PINS = {
 "MAT_URB_Concrete_Cast_001.tres": "159433deb628f69d17aed961e008c7e8cdbf0363b1ca5fed6f20bb3da5701927",
 "MAT_URB_Plaster_Painted_001.tres": "26d578b455fe25fac66845f48184ff9fc1feebe3e50d87ef43a67c023fd3e631",
 "MAT_URB_Stone_Plinth_001.tres": "2ff4efe6b2ea05cae915e59c245e41b5994aaa45f7da2334d634340921284fc8",
 "MAT_URB_Zinc_Weathered_001.tres": "4357c0e5cbd25a7a6752c4b37112a5ff2fde9e9dfb556e2e12a3af541c9edf66",
 "civic-distant-building-drafts/distant_building_family.gd": "38ee0174347d7612084a5459f9431f597ddf60cbf9199cdee8e54ba9ab304a7f",
 "civic-skyline-landmark-drafts/skyline_landmark_family.gd": "2530e8b48eea2ea9d195c5047eba0bbcad9d26827d49386de975b22f7522ebea",
 "textures/TEX_URB_Concrete_Cast_001_AO.png": "ef97602421c7ab47d15be5c9e80586b927c69b8800ff098e42aea3da88885b25",
 "textures/TEX_URB_Concrete_Cast_001_BaseColor.png": "36a1a1ae05b7f6f7021b89a6a5f89d990e6eb395e922ce9d076397b55e15e142",
 "textures/TEX_URB_Concrete_Cast_001_NormalGL.png": "9248761505af800b948f4c654246a432711903379d24e096d244ce3a4b791bab",
 "textures/TEX_URB_Concrete_Cast_001_Roughness.png": "997f26f4e6ac9ae580ba6e517f9dd4989f1fc52d955fd48b5b2f910f9b6f36a5",
 "textures/TEX_URB_Plaster_Painted_001_AO.png": "c8f133af67c91a4935a5ef26899f8ee50bf8743b27c1b1b35eb1bd00dd08eaa5",
 "textures/TEX_URB_Plaster_Painted_001_BaseColor.png": "868dd2815dcfcf97dd15187a52d5a625e15c9b1303c298602be878ad83e0cbbf",
 "textures/TEX_URB_Plaster_Painted_001_NormalGL.png": "e176b1ed5b287a728b87d3453fa6944347171f2ce265957422ddd43b2f078ad0",
 "textures/TEX_URB_Plaster_Painted_001_Roughness.png": "e1471cd5e9ad7e9bd14db2a3e587cb47ed7ac7ee4241e8ce58fcd5db1e53ffc4",
 "textures/TEX_URB_Stone_Plinth_001_AO.png": "aa663862cc0a98416a58eb13181337311613b926ee61043ec9294d8189685672",
 "textures/TEX_URB_Stone_Plinth_001_BaseColor.png": "317959b078db21c7d4bca0b7d9f4e036cf6132a183820878510784ff0807f851",
 "textures/TEX_URB_Stone_Plinth_001_NormalGL.png": "f463ff001269e7aaca4bdc18304a9357e077fb829f4ca65e23a9286476073298",
 "textures/TEX_URB_Stone_Plinth_001_Roughness.png": "71b17fc23c46d726f2c86e48988a6e81a92019759bfde2010eb722f6a56489db",
 "textures/TEX_URB_Zinc_Weathered_001_AO.png": "169bca061bc03a0f28be7e8e32b8d15aff2daa5def3ce38bf5e27569eb0356b9",
 "textures/TEX_URB_Zinc_Weathered_001_BaseColor.png": "1f4f245104a92f60714652eafdcc1287fe85859e6c6cee49e8955367896eba82",
 "textures/TEX_URB_Zinc_Weathered_001_Metallic.png": "bf6e8e136545c8d85d661fa11989a21a4b17fcbf7093d8fd31453295e02afecf",
 "textures/TEX_URB_Zinc_Weathered_001_NormalGL.png": "c9bf5a3ecfa788cd016196281aeaa66bc562531b5bde5d07b928859f9e306940",
 "textures/TEX_URB_Zinc_Weathered_001_Roughness.png": "86f98558f1d11e6cb71c577717f6f2b6d84230496044511ef9dcaf73050266bf"
}
const ALLOWED_KEYS = ["skyline:0","skyline:1","distant:0","distant:1"]
static var _cache:Dictionary = {}
static var _checked:bool=false
static var _source_ok:bool=false

static func preflight()->bool:
 if _checked:return _source_ok
 _checked=true
 for path in SOURCE_PINS:
  if FileAccess.get_sha256("res://"+path)!=SOURCE_PINS[path]:
   push_error("Original immutable scenery source contract mismatch: "+path)
   return false
 _source_ok=true
 return true

static func contract_valid(key:String,token:String)->bool:
 return token==SOURCE_TOKEN and key in ALLOWED_KEYS and preflight()

static func matches_form(p:Node3D,key:String)->bool:
 var script:Script=p.get_script()
 if script==null:return false
 var base:Script=script.get_base_script()
 if base==null:return false
 if key.begins_with("skyline:"):
  return base.resource_path=="res://civic-skyline-landmark-drafts/skyline_landmark_family.gd" and key=="skyline:"+str(p.get("landmark"))
 if key.begins_with("distant:"):
  return base.resource_path=="res://civic-distant-building-drafts/distant_building_family.gd" and key=="distant:"+str(p.get("building_form"))
 return false

static func has_form(key:String,token:String)->bool:
 return contract_valid(key,token) and _cache.has(key)

static func _stored(node:Node)->Dictionary:
 var out={}
 assert(node.get_script()==null and node.owner==null)
 for p in node.get_property_list():
  if (p.usage & PROPERTY_USAGE_STORAGE)!=0 and p.name!="script":
   var v=node.get(p.name)
   out[p.name]=v.duplicate(true) if v is Array or v is Dictionary else v
 return out

static func _apply(node:Node,props:Dictionary)->void:
 # Set mesh before any surface material override slots, preserving any original values.
 if props.has("mesh"):node.set("mesh",props.mesh)
 for k in props:
  if k=="mesh":continue
  var v=props[k]
  node.set(k,v.duplicate(true) if v is Array or v is Dictionary else v)

static func store_form(p:Node3D,key:String,token:String)->bool:
 if not contract_valid(key,token) or not matches_form(p,key) or _cache.has(key):return false
 if p.get_child_count()!=2 or p.get_node_or_null("Near")==null or p.get_node_or_null("Far")==null:return false
 var tiers=[]
 for nm in ["Near","Far"]:
  var tier=p.get_node(nm)
  if not tier is Node3D or tier.get_script()!=null:return false
  var children=[]
  for node in tier.get_children():
   if not node is MeshInstance3D or not node.mesh is ArrayMesh or node.get_script()!=null or node.get_child_count()!=0:return false
   children.append({"name":str(node.name),"properties":_stored(node)})
  if children.is_empty():return false
  tiers.append({"name":nm,"properties":_stored(tier),"children":children})
 _cache[key]={"tiers":tiers,"records":p.actual_records.duplicate(true)}
 return true

static func restore_form(p:Node3D,key:String,token:String)->bool:
 if not has_form(key,token) or not matches_form(p,key) or p.get_child_count()!=0:return false
 var state=_cache[key]
 for spec in state.tiers:
  var tier=Node3D.new();tier.name=spec.name
  _apply(tier,spec.properties);p.add_child(tier)
  for child in spec.children:
   var node=MeshInstance3D.new();node.name=child.name
   _apply(node,child.properties);tier.add_child(node)
 # Deep copy original per-instance generation metadata; never expose shared record mutation.
 p.actual_records=state.records.duplicate(true)
 return true

static func clear_for_new_test()->void:
 # Mesh resource refs persist only while the original/candidate scene nodes need them.
 _cache.clear()
