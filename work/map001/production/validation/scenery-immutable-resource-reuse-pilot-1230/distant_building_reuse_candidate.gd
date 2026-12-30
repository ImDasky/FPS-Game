extends "res://civic-distant-building-drafts/distant_building_family.gd"
const Cache=preload("exact_scenery_mesh_reuse_cache.gd")
func _ready()->void:
 var key="distant:"+str(building_form)
 if not Cache.contract_valid(key,Cache.SOURCE_TOKEN):
  push_error("Unsupported/stale immutable scenery source contract");return
 if Cache.has_form(key,Cache.SOURCE_TOKEN):
  if not Cache.restore_form(self,key,Cache.SOURCE_TOKEN):push_error("Cached immutable form restoration refused")
 else:
  super._ready()
  if not Cache.store_form(self,key,Cache.SOURCE_TOKEN):push_error("Original immutable scenery case could not be captured")
