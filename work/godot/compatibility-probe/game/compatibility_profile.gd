extends RefCounted
## Detached synthetic version/map compatibility only. No account or security claim.
const BUILD := "relay-fixture-v1"
const MAP := "relay-fixture-map-a"

static func inspect(client_build:String,client_map:String) -> Dictionary:
	if client_build!=BUILD:
		return {"compatible":false,"reason":"build_mismatch","message":"Build mismatch. Use the Relay v1 test build."}
	if client_map!=MAP:
		return {"compatible":false,"reason":"map_mismatch","message":"Map mismatch. Use Relay test map A."}
	return {"compatible":true,"reason":"compatible","message":"Build and map match. Ready is available."}
