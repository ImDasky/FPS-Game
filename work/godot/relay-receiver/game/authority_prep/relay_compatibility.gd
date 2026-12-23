extends RefCounted
## Ordinary build/map compatibility metadata, not identity, authentication or integrity.
## Increment on an incompatible Relay protocol revision; map is the actual loaded scene path.
const BUILD := "relay-local-v1"

static func inspect(client_build: String, client_map: String, authority_map: String) -> Dictionary:
	if client_build != BUILD:
		return {"compatible":false,"reason":"build_mismatch","message":"Build mismatch. Open the same Relay build as the local host."}
	if client_map != authority_map:
		return {"compatible":false,"reason":"map_mismatch","message":"Map mismatch. Open the same Relay map as the local host."}
	return {"compatible":true,"reason":"compatible","message":"Build and map match."}
