extends Node
## Authority-owned symbolic health state. No RPCs, scene paths, input,
## geometry, actors, score, or timer ownership. Its caller binds actual
## admitted round/peer/epoch data and owns physical availability.
const FULL := 100
const MAX_SEATS := 20

var _round_id := 0
var _open := false
var _in_reservation := false
var _people: Dictionary = {}
var _last_epoch_by_peer: Dictionary = {}


func _owned() -> bool:
	return is_inside_tree() and multiplayer.has_multiplayer_peer() and multiplayer.is_server() and 		multiplayer.get_unique_id() == 1 and is_multiplayer_authority() and multiplayer.get_remote_sender_id() == 0


func round_id() -> int:
	return _round_id if _owned() else 0


func is_open() -> bool:
	return _owned() and _open


## The caller supplies the current authoritative ready seats. The previous
## round must already be sealed. Validate every row before replacing any state.
func open_round(next_round: int, seats: Array) -> Dictionary:
	if not _owned():return _reject("not_authority")
	if _in_reservation:return _reject("reservation_busy")
	if _open or next_round < 1 or (_round_id != 0 and next_round != _round_id + 1):
		return _reject("wrong_generation")
	if seats.is_empty() or seats.size() > MAX_SEATS:return _reject("invalid_roster")
	var candidate: Dictionary = {}
	var epochs: Dictionary = {}
	for raw in seats:
		if not raw is Dictionary or not _int_fields(raw,["peer","team","epoch"]):
			return _reject("invalid_roster")
		var row: Dictionary=raw
		var id: int=row.peer
		var epoch: int=row.epoch
		if id<=1 or row.team not in [1,2] or epoch<=int(_last_epoch_by_peer.get(id,0)) or candidate.has(id) or epochs.has(epoch):
			return _reject("invalid_roster")
		epochs[epoch]=true
		candidate[id]={"round":next_round,"peer":id,"team":row.team,"epoch":epoch,"revision":1,"serial":0,
			"health":FULL,"zero_transitions":0,"returns":0,"waiting":false}
	_round_id=next_round
	_people=candidate
	for id:int in _people:
		_last_epoch_by_peer[id]=_people[id].epoch
	_open=true
	return {"verdict":"applied","transition":"round_opened","round":_round_id,"seats":_people.duplicate(true)}


func seal_round(round: int) -> Dictionary:
	if not _owned():return _reject("not_authority")
	if _in_reservation:return _reject("reservation_busy")
	if not _open or round!=_round_id:return _reject("wrong_generation")
	_open=false
	return {"verdict":"applied","transition":"round_sealed","round":round}


## Apply an authoritative in-game meter event. A zero transition reserves the
## caller's actual availability effect before writing any value or consuming
## the sequence. The synchronous reservation gets a copy of the normalized
## event and returns true only when the authority accepts the effect.
func apply_symbol(event: Dictionary, reserve_zero: Callable=Callable()) -> Dictionary:
	if not _owned():return _reject("not_authority")
	if _in_reservation:return _reject("reservation_busy")
	if not _int_fields(event,["round","peer","epoch","serial","units"]):return _reject("invalid_envelope")
	if not _open or event.round!=_round_id:return _reject("wrong_generation")
	if not _people.has(event.peer):return _reject("unknown_seat")
	var row:Dictionary=_people[event.peer]
	if event.epoch!=row.epoch:return _reject("retired_epoch")
	if event.serial<=row.serial:return _reject("duplicate_symbol")
	if row.waiting:return _reject("actor_unavailable")
	if event.serial!=row.serial+1:return _reject("nonconsecutive_symbol")
	if event.units<1 or event.units>FULL:return _reject("invalid_units")
	var next:int=maxi(0,int(row.health)-int(event.units))
	if next==0:
		if not reserve_zero.is_valid():return _reject("zero_reservation_missing")
		_in_reservation=true
		var accepted:Variant=reserve_zero.call({"round":_round_id,"peer":row.peer,"epoch":row.epoch,
			"serial":event.serial,"units":event.units})
		_in_reservation=false
		if typeof(accepted)!=TYPE_BOOL or not bool(accepted):return _reject("availability_refused")
		row.waiting=true
		row.zero_transitions+=1
	row.health=next
	row.serial=event.serial
	row.revision+=1
	return {"verdict":"applied","transition":"empty" if next==0 else "reduced","state":row.duplicate(true)}


## Called only after the physical owner confirms the existing actor's actual
## return and fresh motion epoch. Not a substitute for a spawn/physics check.
func confirm_authored_return(round: int, peer: int, retired_epoch: int, fresh_epoch: int) -> Dictionary:
	if not _owned():return _reject("not_authority")
	if _in_reservation:return _reject("reservation_busy")
	if not _open or round!=_round_id:return _reject("wrong_generation")
	if not _people.has(peer):return _reject("unknown_seat")
	var row:Dictionary=_people[peer]
	if not row.waiting:return _reject("actor_not_unavailable")
	if row.epoch!=retired_epoch or fresh_epoch<=int(_last_epoch_by_peer[peer]):
		return _reject("retired_epoch")
	for id:int in _people:
		if id!=peer and fresh_epoch==_people[id].epoch:return _reject("duplicate_epoch")
	row.epoch=fresh_epoch
	row.health=FULL
	row.serial=0
	row.revision+=1
	row.returns+=1
	row.waiting=false
	_last_epoch_by_peer[peer]=fresh_epoch
	return {"verdict":"applied","transition":"restored","state":row.duplicate(true)}


func observe(peer: int) -> Dictionary:
	return _people[peer].duplicate(true) if _owned() and _people.has(peer) else {}


static func _int_fields(payload: Dictionary, fields: Array[String]) -> bool:
	for key: String in fields:
		if typeof(payload.get(key))!=TYPE_INT:return false
	return true


static func _reject(reason: String) -> Dictionary:
	return {"verdict":reason}
