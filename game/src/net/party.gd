class_name Party
extends Node
## Friends who play together: the room, who sits in it, and the letters that
## go to and fro while they play. Exactly one at a time, held by the game;
## the windows (screens/party.gd) only show it. The host decides everything.

signal changed # the room, somebody came or went
signal started # a game begins: `match_` is there
signal ended(result: Dictionary)
signal closed_(why: String)

const VERSION := 1
const PATIENCE := 7.0 # seconds until a door that nobody opens is given up

static var now: Party
static var _book := {}

var game: Game
var link: Link
var finder: Finder
var room := {} # {mode, place, players: [{id, name, side, ready}], playing}
var me := 1
var name_ := ""
var token := randi() # this telephone, if it falls out and comes again
var code := "" # of a room on the server
var game_: Node # the Arena or the Race that is being played
var _spec := {} # of what is being played
var _tokens := {} # token -> player id
var _gone := {} # player id -> true: his place is kept
var _wait := 0.0
var _since := 0.0
var _sides := [] # of the first round


static func open(owner_game: Game) -> Party:
	shut()
	now = Party.new()
	now.game = owner_game
	now.name_ = Options.player if Options.player != "" else Loc.t("birga.ism_yoq")
	owner_game.add_child(now)
	return now


static func shut() -> void:
	if now and is_instance_valid(now):
		now.leave()
	now = null


# --- the room -------------------------------------------------------------------

func hosting() -> bool:
	return link == null or link.host


static func rules() -> Dictionary:
	if _book.is_empty():
		_book = JSON.parse_string(FileAccess.get_file_as_string("res://data/birga.json"))
	return _book


## A new room. `how`: "yolg'iz" nobody else, "wifi", or the address of the server.
func host(mode: String, how := "wifi") -> bool:
	room = {"mode": mode, "place": 0, "players": [{"id": 1, "name": name_, "side": 0, "ready": true}], "playing": false}
	me = 1
	_tokens = {token: 1}
	if how == "wifi":
		var lan := Link.LanLink.new()
		if not lan.open():
			return false
		link = lan
		finder = Finder.new()
		finder.listen(func() -> Dictionary:
			return {"port": lan.used, "name": name_, "mode": room.mode, "count": room.players.size(), "most": most()})
	elif how != "yolg'iz":
		var far := Link.RelayLink.new()
		link = far
		far.room.connect(func(c: String) -> void:
			code = c
			changed.emit())
		far.refused.connect(_refused)
		if not far.open(how):
			return false
	_wire()
	changed.emit()
	return true


func join(address: String, port: int) -> bool:
	var lan := Link.LanLink.new()
	link = lan
	_wire()
	_since = PATIENCE
	return lan.join(address, port)


func join_code(server: String, what: String) -> bool:
	var far := Link.RelayLink.new()
	link = far
	far.refused.connect(_refused)
	_wire()
	_since = PATIENCE * 2.0
	return far.join(server, what)


func _refused(why: String) -> void:
	_close("birga." + why)


func _wire() -> void:
	if link == null:
		return
	link.joined.connect(_joined)
	link.left.connect(_left)
	link.got.connect(_got)


func most() -> int:
	return int(rules().modes[room.mode].most)


func player(id: int) -> Dictionary:
	for p: Dictionary in room.get("players", []):
		if int(p.id) == id:
			return p
	return {}


func _joined(id: int) -> void:
	if link.host:
		return # he says his name first
	me = link.me
	link.send(1, ["salom", VERSION, name_, token])


func _left(id: int) -> void:
	if not link.host:
		_close("birga.uzildi")
		return
	if player(id).is_empty():
		return
	if room.playing:
		_gone[id] = true
		if game_ and game_.has_method("abandon"):
			game_.abandon(id)
	else:
		_drop(id)
	_tell_room()


func _drop(id: int) -> void:
	room.players = room.players.filter(func(p: Dictionary) -> bool: return int(p.id) != id)
	_gone.erase(id)
	for t: int in _tokens.keys():
		if _tokens[t] == id:
			_tokens.erase(t)


func _close(why: String) -> void:
	stop()
	room = {}
	if link:
		link.close()
		link = null
	closed_.emit(why)


func leave() -> void:
	stop()
	if link:
		link.close()
		link = null
	if finder:
		finder.close()
		finder = null
	room = {}
	if now == self:
		now = null
	queue_free()


func _process(delta: float) -> void:
	if link:
		link.poll()
	if link and not link.host and room.is_empty():
		_since -= delta
		if _since < 0.0:
			_close("birga.javob_yoq")
			return
	if finder and link and link.host:
		finder.poll(delta)
	if game_:
		_wait -= delta
		if _wait <= 0.0:
			_wait = 1.0 / Arena.RATE
			_write()


# --- what the others say ------------------------------------------------------------

func _got(from: int, what: Variant) -> void:
	if not what is Array or what.is_empty() or not what[0] is String:
		return
	if link.host:
		_from_guest(from, what)
	else:
		_from_host(what)


func _from_guest(id: int, what: Array) -> void:
	var p := player(id)
	if p.is_empty():
		if what[0] == "salom" and what.size() == 4 and what[3] is int:
			_welcome(id, what)
		return
	match what[0]:
		"taraf":
			if not room.playing:
				p.side = 1 - int(p.side)
				_tell_room()
		"tayyor":
			p.ready = bool(what[1]) if what.size() > 1 else true
			_tell_room()
		"in":
			if game_ is Arena and what.size() == 2 and what[1] is PackedByteArray:
				game_.fingers(id, what[1])
		"ot":
			if game_ is Race and what.size() == 5:
				game_.heard(id, what)


func _welcome(id: int, what: Array) -> void:
	if int(what[1]) != VERSION:
		link.send(id, ["yoq", "birga.versiya"])
		return
	var old: int = _tokens.get(what[3], 0)
	if old != 0 and _gone.has(old): # he has fallen out and is here again
		var place := player(old)
		place.id = id
		_gone.erase(old)
		_tokens[what[3]] = id
		if game_:
			for s: Dictionary in _spec.slots:
				if int(s.id) == old:
					s.id = id
			game_.renumber(old, id)
			link.send(id, ["xona", room])
			link.send(id, ["bosh", _spec])
			for e: Array in game_.roll():
				link.send(id, ["h", e])
			if game_.has_method("welcome"):
				game_.welcome(id)
		_tell_room()
		return
	if room.playing or room.players.size() >= most():
		link.send(id, ["yoq", "birga.band"])
		return
	_tokens[what[3]] = id
	var sides := [0, 0]
	for p: Dictionary in room.players:
		sides[int(p.side)] += 1
	room.players.append({"id": id, "name": str(what[2]).strip_edges().left(14), "side": 1 if sides[1] < sides[0] else 0, "ready": false})
	Sound.play("tovush/qongiroq_kichik_1", 0.7)
	_tell_room()


func _tell_room() -> void:
	if link and link.host:
		link.send(0, ["xona", room])
	changed.emit()


func _from_host(what: Array) -> void:
	match what[0]:
		"xona":
			if what[1] is Dictionary and what[1].has("players"):
				room = what[1]
				changed.emit()
		"bosh":
			if what[1] is Dictionary and what[1].has("slots"):
				_begin(what[1])
		"s":
			if game_ and what[1] is PackedByteArray:
				game_.read(what[1])
		"h":
			if game_ and what[1] is Array:
				game_.hear(what[1])
		"oxir":
			stop()
			ended.emit(what[1])
		"yoq":
			_close(str(what[1]))


# --- what one does in the room --------------------------------------------------------

func change_side() -> void:
	if hosting():
		var p := player(me)
		p.side = 1 - int(p.side)
		_tell_room()
	else:
		link.send(1, ["taraf"])


func ready_(on: bool) -> void:
	if not hosting():
		link.send(1, ["tayyor", on])


func choose(mode: String) -> void:
	if hosting() and not room.playing and rules().modes.has(mode) and room.players.size() <= int(rules().modes[mode].most):
		room.mode = mode
		_tell_room()


func next_place() -> void:
	if hosting():
		room.place = (int(room.place) + 1) % rules().places.size()
		_tell_room()


func may_start() -> bool:
	return hosting() and not room.is_empty() and not room.playing and room.players.all(func(p: Dictionary) -> bool: return p.ready)


# --- the game ---------------------------------------------------------------------------

func start() -> void:
	if not may_start():
		return
	room.playing = true
	_sides = []
	_gone = {}
	_tell_room()
	_deal(1)


## Lays out the next round and tells everybody.
func _deal(round_: int, before := {}) -> void:
	var book := rules()
	var place: Dictionary = book.places[int(room.place)]
	var spec := {"mode": room.mode, "round": round_, "seed": randi() % 100000, "hour": place.hour, "before": before, "slots": []}
	var count := [0, 0]
	for p: Dictionary in room.players:
		var side := int(p.side) if room.mode == "talon" else 0
		if round_ == 2:
			side = 1 - side
		var faces: Array = book.faces[side]
		spec.slots.append({"id": int(p.id), "name": str(p.name), "side": side, "face": faces[count[side] % faces.size()]})
		count[side] += 1
	var world := game.world
	world.put(Vector2(place.at[0], place.at[1]), float(place.way))
	if room.mode == "poyga":
		spec.gates = Race.lay(world, book.poyga, Vector2(place.at[0], place.at[1]), float(place.way), int(spec.seed))
	else:
		spec.middle = _level(Vector2(place.at[0], place.at[1]))
		spec.way = float(place.way)
	if link:
		link.send(0, ["bosh", spec])
	_begin(spec)


## Flat and free ground near this place, the same for all.
func _level(at: Vector2) -> Vector2:
	var world := game.world
	var best := at
	var least := INF
	for i in 40:
		var spot := at + Vector2.from_angle(i * 2.4) * i * 2.0
		var bad := i * 0.2
		for j in 16:
			var p := spot + Vector2.from_angle(j * TAU / 16.0) * (5.0 + 5.0 * (j % 3))
			bad += absf(world.ground.height(p) - world.ground.height(spot)) * 2.0
			bad += (6.0 if world.places.solid(p) else 0.0) + (20.0 if world.ground.height(p) < Ground.WATER + 0.4 else 0.0)
		if bad < least:
			least = bad
			best = spot
	return best


func _begin(spec: Dictionary) -> void:
	stop()
	_spec = spec
	room.playing = true
	if spec.mode == "poyga":
		game_ = Race.new(game, spec, me, not hosting())
	else:
		game_ = Arena.new(game, spec, me, not hosting())
	game_.tells.connect(func(e: Array) -> void:
		if link and link.host:
			link.send(0, ["h", e]))
	game_.enter()
	if hosting():
		game_.over.connect(func(_won: bool) -> void: _round_over.call_deferred())
	started.emit()


## So many letters a second: the host writes where all are, a guest his fingers.
func _write() -> void:
	if link == null:
		return
	if link.host:
		link.send(0, ["s", game_.letter()], false)
	elif game_ is Arena:
		link.send(1, ["in", game_.captain.written()], false)
	else:
		link.send(1, game_.written(), false)


func _round_over() -> void:
	if game_ == null:
		return
	var out: Dictionary = game_.result()
	if room.mode == "talon" and int(_spec.round) == 1:
		stop()
		_deal(2, out)
		return
	if room.mode == "talon":
		out = {"mode": "talon", "a": int(_spec.before.stolen), "b": int(out.stolen), "left": [float(_spec.before.left), float(out.left)],
				"a_ids": _ids(1), "b_ids": _ids(0)}
	stop()
	room.playing = false
	for id: int in _gone.keys():
		_drop(id)
	for p: Dictionary in room.players:
		p.ready = int(p.id) == 1
	if link:
		link.send(0, ["oxir", out])
	_tell_room()
	ended.emit(out)


## Who was a robber in the first round (1), and who in the second (0).
func _ids(side: int) -> Array:
	return room.players.filter(func(p: Dictionary) -> bool: return int(p.side) == side).map(func(p: Dictionary) -> int: return int(p.id))


func stop() -> void:
	if game_ and is_instance_valid(game_):
		game_.go()
		game_.queue_free()
	game_ = null
	if not room.is_empty():
		room.playing = false
