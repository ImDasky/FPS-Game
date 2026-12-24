@tool
extends RefCounted
## UV0 U follows the mould draw lay. For mesh UVs in metres use (1, 1);
## normalized 72x50mm patch: use (.072,.05). Never mutate the shared source.
const BASE = preload("MAT_URB_MouldLayIvory_003.tres")
const PITCH_M:= Vector2(.064,.048)
static func for_uv_extent(metres_per_uv:Vector2=Vector2.ONE, physical_relief:float=1.0) -> StandardMaterial3D:
	if metres_per_uv.x<=0.0 or metres_per_uv.y<=0.0 or minf(metres_per_uv.x,metres_per_uv.y)<.000001 or not metres_per_uv.is_finite() or not is_finite(physical_relief) or physical_relief<0.0 or physical_relief>1.0: return null
	var mat:StandardMaterial3D=BASE.duplicate(false)
	mat.uv1_scale=Vector3(metres_per_uv.x/PITCH_M.x,metres_per_uv.y/PITCH_M.y,1.0)
	mat.normal_scale=.25*physical_relief
	return mat
