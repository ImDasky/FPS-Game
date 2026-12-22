extends SceneTree
const State = preload("res://authority_prep/relay_session.gd")
const Link = preload("res://authority_prep/relay_session_link.gd")
var failed := 0
var total := 0
var spawned: Array[int] = []
var removed: Array[int] = []
var checks: Array[Dictionary] = []

func _initialize() -> void:
	_run.call_deferred()

func verify(ok: bool, name: String) -> void:
	checks.append({"check":name,"pass":ok})
	total += 1
	if not ok:
		failed += 1
		printerr("FAIL: ", name)

func _run() -> void:
	var s = State.new()
	root.add_child(s)
	var l = Link.new()
	root.add_child(l)
	var a := Transform3D(Basis.IDENTITY, Vector3(-0.6,0,9))
	var b := Transform3D(Basis.IDENTITY, Vector3(0.6,0,9))
	var good: Array[Transform3D] = [a,b]
	var equal: Array[Transform3D] = [a,a]
	s.player_spawned.connect(func(p: int, _slot:int, _spawn:Transform3D): spawned.append(p))
	s.player_removed.connect(func(p: int): removed.append(p))
	verify(s.mark_peer_ready(19) == ERR_UNAVAILABLE, "unconfigured does not admit")
	verify(s.configure(equal) == ERR_INVALID_PARAMETER, "coincident slots rejected")
	verify(s.configure(good) == OK, "distinct finite slots accepted")
	verify(l.bind_authority(s) == OK and l.signal_client_ready() != OK, "server link cannot pose as local client")
	verify(s.mark_peer_ready(1) == ERR_INVALID_PARAMETER, "authority id excluded")
	verify(s.mark_peer_ready(19) == OK and s.snapshot().seats.is_empty(), "one ready cannot spawn")
	verify(s.mark_peer_ready(19) == ERR_ALREADY_IN_USE, "duplicate ready rejected")
	verify(s.remove_peer(19) == OK and s.snapshot().ready.is_empty(), "waiting disconnect frees slot")
	verify(s.mark_peer_ready(19)==OK and s.mark_peer_ready(5)==OK, "two distinct peers start")
	var snap: Dictionary = s.snapshot()
	verify(snap.phase=="ACTIVE" and spawned==[5,19], "immutable peer order not arrival order")
	verify(snap.seats[0].slot==0 and snap.seats[0].spawn==a and snap.seats[1].slot==1 and snap.seats[1].spawn==b, "server assigns marker transforms")
	snap.seats[0]["peer_id"] = 900
	verify(s.snapshot().seats[0].peer_id == 5, "external snapshot mutation isolated")
	verify(s.mark_peer_ready(21)==ERR_UNAVAILABLE and s.mark_peer_ready(5)==ERR_ALREADY_IN_USE, "live round won't allocate or duplicate")
	verify(s.remove_peer(21)==ERR_DOES_NOT_EXIST and s.snapshot().phase=="ACTIVE", "untracked departure has no effect")
	verify(s.remove_peer(19)==OK and s.snapshot().phase=="ENDED" and removed==[5,19], "active departure ends and removes both")
	verify(s.end_round("twice")==ERR_UNAVAILABLE and s.configure(good)==ERR_ALREADY_IN_USE, "closed session can't be reused")
	var t = State.new()
	root.add_child(t)
	verify(t.configure(good)==OK and t.mark_peer_ready(33)==OK and t.mark_peer_ready(22)==OK, "new node starts a clean round")
	verify(t.end_round("complete")==OK and t.snapshot().seats.is_empty() and t.snapshot().reason=="complete", "explicit completion clears all seats")
	var shadow = State.new()
	root.add_child(shadow)
	shadow.set_multiplayer_authority(9)
	verify(shadow.configure(good)==ERR_UNAUTHORIZED and shadow.mark_peer_ready(19)==ERR_UNAUTHORIZED, "non-authority node cannot mutate session")
	print("G08_UNIT " + JSON.stringify({"checks":checks,"total":total,"failed":failed}))
	quit(0 if failed==0 else 1)
