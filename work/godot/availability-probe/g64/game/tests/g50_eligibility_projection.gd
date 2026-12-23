extends "res://objective/relay_objective.gd"
## Existing G19 remains the two-seat authority and the exact G12 objective
## decides scores. This detached seam only selects current eligible bodies.
var omitted_peer_id := 0
var plant_omission_disabled := false

func sample_tick(server_tick:int, live_roster:Array) -> Dictionary:
	if omitted_peer_id<=1 or plant_omission_disabled:
		return super.sample_tick(server_tick,live_roster)
	var eligible:Array=live_roster.filter(func(row:Dictionary) -> bool: return row.peer_id!=omitted_peer_id)
	return super.sample_tick(server_tick,eligible)
