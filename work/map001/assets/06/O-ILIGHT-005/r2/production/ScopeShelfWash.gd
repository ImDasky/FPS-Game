extends RefCounted
## Explicit opt-in. Stage authors assign receiver geometry to an approved shared
## render category once. This helper never edits other meshes or claims a bit.
## AreaLight3D cannot cast Compatibility shadows; layer filtering is NOT a substitute
## for occlusion inside a single receiver mesh.
static func bind(light: AreaLight3D, receiver_bit: int, recipients: Array, must_exclude: Array = []) -> Dictionary:
 if light == null or receiver_bit < 1 or receiver_bit > 20 or recipients.is_empty() or light.light_cull_mask != 0:
  return {}
 var bit := 1 << (receiver_bit - 1)
 for receiver in recipients:
  if not is_instance_valid(receiver) or not receiver is GeometryInstance3D or not (receiver.layers & bit):
   return {}
 for nonreceiver in must_exclude:
  if not is_instance_valid(nonreceiver) or not nonreceiver is GeometryInstance3D or (nonreceiver.layers & bit):
   return {}
 light.light_cull_mask = bit
 return {"light":weakref(light),"bit":bit}
static func restore(binding: Dictionary) -> bool:
 if not binding.has("light") or not binding.has("bit"):
  return false
 var source=binding.light.get_ref()
 if source == null or source.light_cull_mask != binding.bit:
  return false
 source.light_cull_mask=0
 binding.clear()
 return true
