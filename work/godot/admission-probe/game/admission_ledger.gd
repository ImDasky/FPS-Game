extends RefCounted
## Server-side lobby membership only. No networking, actor, gameplay, identity system,
## authentication, timeouts or automatic midround side switches are implied.
const MAX_PLAYERS := 20

var _limit: int
var _teams_by_peer: Dictionary = {}
var _revision := 0

func _init(limit: int = MAX_PLAYERS) -> void:
	_limit=clampi(limit,1,MAX_PLAYERS)

func size() -> int:
	return _teams_by_peer.size()

func contains(peer: int) -> bool:
	return _teams_by_peer.has(peer)

func team_counts() -> Array[int]:
	var counts: Array[int]=[0,0]
	for team in _teams_by_peer.values():
		counts[int(team)-1]+=1
	return counts

## The owner serializes this small synchronous allocation. There is no await
## between checking capacity and recording the newly granted seat.
func admit(peer: int) -> Dictionary:
	if peer<=1:
		return {"accepted":false,"reason":"not_participant","team":0}
	if _teams_by_peer.has(peer):
		return {"accepted":false,"reason":"already_admitted","team":0}
	if size()>=_limit:
		return {"accepted":false,"reason":"full","team":0,"message":"Match full. %d of %d seats are occupied."%[size(),_limit]}
	var counts:=team_counts()
	var side:=1 if counts[0]<=counts[1] else 2
	_teams_by_peer[peer]=side
	_revision+=1
	return {"accepted":true,"reason":"admitted","team":side,"message":"Seat accepted. Team %d."%side}

func leave(peer: int) -> bool:
	if not _teams_by_peer.erase(peer):return false
	_revision+=1
	return true

func snapshot() -> Dictionary:
	var ids:=_teams_by_peer.keys()
	ids.sort()
	var rows: Array[Dictionary]=[]
	for id:int in ids:
		rows.append({"peer_id":id,"team":int(_teams_by_peer[id])})
	return {"revision":_revision,"size":size(),"limit":_limit,"teams":team_counts(),"seats":rows}
