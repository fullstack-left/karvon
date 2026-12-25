class_name Race
extends Node3D
## Horses from torch to torch over the open land. Every telephone moves its own
## rider at once and tells the host where he is; the host leads the horses of
## nobody, and says who was there first.
## `spec`: {slots, gates: [Vector2], seed}

signal tells(event: Array)
signal over(won: bool)

const START := 3.2 # seconds of silence before the horn
const ROWS := 3.0 # metres between two horses at the start
const COATS := ["ot_jiyron", "ot_qora", "ot_saman"]

var game: Game
var world: World
var spec: Dictionary
var rules: Dictionary
var my := 1
var ghost := false
var clock := -START
var runners := {} # id -> {name, place, way, speed, gate, time, node, man, aim, bot}
var broken := false
var _left := INF # seconds until the slow ones are sent home
var _marks: Array[Node3D] = []
var _done := false


func _init(owner_game: Game, what: Dictionary, mine: int, guest: bool) -> void:
	game = owner_game
	world = game.world
	spec = what
	my = mine
	ghost = guest
	rules = Party.rules().poyga


## Torches in the open land, each in sight of the last: dry, free, not in a town.
static func lay(land: World, book: Dictionary, from: Vector2, way: float, seed_value: int) -> Array:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value
	var list := [from]
	var at := from
	for i in int(book.gates):
		var best := at
		var least := INF
		for j in 40:
			var turn := rng.randf_range(-0.9, 0.9) * (1.0 + j / 20.0)
			var spot := at + Vector2.from_angle(way + turn) * rng.randf_range(float(book.apart[0]), float(book.apart[1]))
			var bad := absf(turn) * 0.5 + _bad(land, at, spot)
			if bad < least:
				least = bad
				best = spot
		way = (best - at).angle()
		at = best
		list.append(at)
	return list


static func _bad(land: World, from: Vector2, to: Vector2) -> float:
	var sum := 0.0
	var steps := int(from.distance_to(to) / 8.0)
	for i in range(1, steps + 1):
		var p := from.lerp(to, float(i) / steps)
		sum += 60.0 if land.ground.height(p) < Ground.WATER + 0.3 else 0.0
		sum += maxf(0.0, land.ground.slope(p).length() - 0.35) * 12.0
	for id: String in land.places.map.places:
		var far := Geometry2D.get_closest_point_to_segment(land.places.map.places[id].pos, from, to).distance_to(land.places.map.places[id].pos)
		sum += maxf(0.0, (170.0 if "sh" in land.places.map.places[id].type else 60.0) - far) * 0.6
	var edge: Array = land.places.map.edge
	if to.x < edge[0] + 80 or to.y < edge[1] + 80 or to.x > edge[2] - 80 or to.y > edge[3] - 80:
		sum += 200.0
	return sum


func _ready() -> void:
	var way: float = (spec.gates[1] - spec.gates[0]).angle()
	var list: Array = spec.slots.duplicate()
	for i in int(rules.bots) if list.size() < 4 else 0:
		if list.size() < 4:
			list.append({"id": -1 - i, "name": Loc.t("birga.bot_%d" % (i + 1)), "face": ["qoriqchi", "dehqon", "savdogar"][i % 3], "bot": true})
	for i in list.size():
		var s: Dictionary = list[i]
		var place: Vector2 = spec.gates[0] + Vector2.from_angle(way + PI / 2.0) * (i - (list.size() - 1) / 2.0) * ROWS
		var horse := Camel.new(COATS[i % 3])
		var man := Person.new(s.face)
		man.mount(horse)
		add_child(horse)
		runners[int(s.id)] = {"name": s.name, "place": place, "way": way, "speed": 0.0, "gate": 0, "time": -1.0, "node": horse, "man": man,
				"aim": place, "going": Vector2.ZERO, "bot": s.get("bot", false), "pace": 0.0}
	var rng := RandomNumberGenerator.new()
	rng.seed = int(spec.seed)
	for r: Dictionary in runners.values():
		r.pace = rng.randf_range(float(rules.bot_speed[0]), float(rules.bot_speed[1]))
	world.rider.put(runners[my].place, way)
	world.caravan.lead.visible = false
	for g: Vector2 in spec.gates.slice(1):
		_torches(g)


func _torches(at: Vector2) -> void:
	var gate := Node3D.new()
	var i: int = _marks.size()
	var way: float = (spec.gates[i + 1] - spec.gates[i]).angle()
	for hand: float in [-1.0, 1.0]:
		var p := at + Vector2.from_angle(way + PI / 2.0) * hand * float(rules.wide) * 0.5
		var f := Fire.new()
		f.position = world.ground.spot(p)
		gate.add_child(f)
		var pole := MeshInstance3D.new()
		var rod := CylinderMesh.new()
		rod.top_radius = 0.09
		rod.bottom_radius = 0.12
		rod.height = 6.0
		pole.mesh = rod
		pole.position = world.ground.spot(p) + Vector3.UP * 3.0
		var paint := StandardMaterial3D.new()
		paint.albedo_color = Color("#8a2a2f")
		pole.material_override = paint
		gate.add_child(pole)
	add_child(gate)
	_marks.append(gate)


func gate_of(id: int) -> int:
	return runners[id].gate


func last() -> int:
	return spec.gates.size() - 1


## 1 for the first: more gates, then nearer to the next.
func rank(id: int) -> int:
	var mine: Dictionary = runners[id]
	var before := 1
	for other: int in runners:
		var r: Dictionary = runners[other]
		if other == id:
			continue
		if r.time >= 0.0 and (mine.time < 0.0 or r.time < mine.time):
			before += 1
		elif mine.time < 0.0 and r.time < 0.0 and (r.gate > mine.gate or r.gate == mine.gate and _far(r) < _far(mine)):
			before += 1
	return before


func _far(r: Dictionary) -> float:
	return r.place.distance_to(spec.gates[mini(r.gate + 1, last())])


# --- time -------------------------------------------------------------------------------

func _process(delta: float) -> void:
	step(minf(delta, 0.05))


func step(delta: float) -> void:
	clock += delta
	var me: Dictionary = runners[my]
	var rider := world.rider
	if clock < 0.0 or me.time >= 0.0:
		rider.steer = Vector2.ZERO
	me.place = rider.place
	me.way = rider.heading
	me.speed = rider.speed
	_pass(my)
	for id: int in runners:
		var r: Dictionary = runners[id]
		if id != my:
			if r.bot and not ghost and clock >= 0.0:
				_lead(r, delta)
				_pass(id)
			elif not r.bot or ghost:
				r.aim += r.going * delta
				r.place = r.place.lerp(r.aim, 1.0 - exp(-9.0 * delta))
		_stand(r, delta)
	for i in _marks.size(): # only the next one burns high
		_marks[i].visible = i >= me.gate and i < me.gate + 3
	if not ghost and not _done:
		_count(delta)


func _stand(r: Dictionary, delta: float) -> void:
	var eye := world.rig.camera.position
	var horse: Camel = r.node
	horse.position = world.ground.spot(r.place)
	horse.rotation.y = lerp_angle(horse.rotation.y, r.way - PI / 2.0, 1.0 - exp(-10.0 * delta)) if delta > 0.0 else r.way - PI / 2.0
	horse.step(delta, r.speed, eye.distance_to(horse.position))
	r.man.ride(r.speed)
	r.man.step(delta, eye.distance_to(horse.position))


func _lead(r: Dictionary, delta: float) -> void:
	var goal: float = r.pace if r.time < 0.0 else 0.0
	r.speed = move_toward(r.speed, goal * clampf(1.0 - world.ground.slope(r.place).dot(Vector2.from_angle(r.way)), 0.6, 1.1), 4.0 * delta)
	if r.time < 0.0:
		var to: Vector2 = spec.gates[mini(r.gate + 1, last())]
		r.way = rotate_toward(r.way, (to - r.place).angle(), 1.6 * delta)
	r.place += Vector2.from_angle(r.way) * r.speed * delta


## Through between the torches?
func _pass(id: int) -> void:
	var r: Dictionary = runners[id]
	if r.time >= 0.0 or clock < 0.0 or r.place.distance_to(spec.gates[r.gate + 1]) > float(rules.wide):
		return
	r.gate += 1
	if id == my:
		Sound.play("tovush/qongiroq_kichik_1" if r.gate < last() else "tovush/shox", 0.9)
	if r.gate == last() and not ghost:
		r.time = clock
		tells.emit(["marra", id, clock])
	elif r.gate == last():
		r.gate -= 1 # the host says when he is there
		r.time = -1.0


func _count(delta: float) -> void:
	var all := runners.values().filter(func(r: Dictionary) -> bool: return not r.bot)
	if _left == INF and runners.values().any(func(r: Dictionary) -> bool: return r.time >= 0.0):
		_left = float(rules.after)
	_left -= delta
	if all.all(func(r: Dictionary) -> bool: return r.time >= 0.0) or _left <= 0.0:
		_done = true
		get_tree().create_timer(2.5).timeout.connect(func() -> void: over.emit(true))


# --- letters --------------------------------------------------------------------------------

## A guest: here I am.
func written() -> Array:
	var r: Dictionary = runners[my]
	return ["ot", r.place, r.way, r.speed, r.gate]


func heard(id: int, what: Array) -> void:
	if not runners.has(id) or not what[1] is Vector2 or not what[4] is int:
		return
	var r: Dictionary = runners[id]
	if (what[1] as Vector2).distance_to(r.aim) > 60.0 and clock > 0.0: # nobody flies
		return
	_aim(r, what[1], float(what[2]), clampf(float(what[3]), 0.0, 14.0))
	if clock >= 0.0 and r.time < 0.0 and r.aim.distance_to(spec.gates[r.gate + 1]) < float(rules.wide) + 6.0:
		r.gate += 1
		if r.gate == last():
			r.time = clock
			tells.emit(["marra", id, clock])


static func _aim(r: Dictionary, place: Vector2, way: float, speed: float) -> void:
	r.aim = place
	r.way = way
	r.speed = speed
	r.going = Vector2.from_angle(way) * speed


func letter() -> PackedByteArray:
	var out := PackedByteArray()
	out.resize(3 + runners.size() * 14)
	out.encode_s16(0, clampi(roundi(clock * 10.0), -32000, 32000))
	out[2] = runners.size()
	var at := 3
	for id: int in runners:
		var r: Dictionary = runners[id]
		out.encode_s32(at, id)
		out.encode_s16(at + 4, roundi(r.place.x * 4.0))
		out.encode_s16(at + 6, roundi(r.place.y * 4.0))
		out.encode_s16(at + 8, roundi(wrapf(r.way, -PI, PI) * 1000.0))
		out[at + 10] = clampi(roundi(r.speed * 15.0), 0, 255)
		out[at + 11] = r.gate
		out.encode_u16(at + 12, 65535 if r.time < 0.0 else roundi(r.time * 10.0))
		at += 14
	return out


func read(bytes: PackedByteArray) -> void:
	if bytes.size() < 3 or bytes.size() != 3 + bytes[2] * 14:
		return
	clock = lerpf(clock, bytes.decode_s16(0) / 10.0, 0.2)
	var at := 3
	for i in bytes[2]:
		var id := bytes.decode_s32(at)
		if runners.has(id):
			var r: Dictionary = runners[id]
			if id != my:
				_aim(r, Vector2(bytes.decode_s16(at + 4), bytes.decode_s16(at + 6)) / 4.0, bytes.decode_s16(at + 8) / 1000.0, bytes[at + 10] / 15.0)
				r.gate = bytes[at + 11]
			else:
				r.gate = maxi(r.gate, bytes[at + 11])
			if bytes.decode_u16(at + 12) != 65535:
				r.time = bytes.decode_u16(at + 12) / 10.0
		at += 14


func hear(e: Array) -> void:
	if e[0] == "marra" and runners.has(int(e[1])):
		runners[int(e[1])].time = float(e[2])
		if int(e[1]) == my:
			runners[my].gate = last()
			Sound.play("tovush/shox", 0.9)


func roll() -> Array:
	return []


# --- coming and going -------------------------------------------------------------------------

func enter() -> void:
	world.stage.clear()
	world.put(spec.gates[0], (spec.gates[1] - spec.gates[0]).angle())
	world.caravan.visible = false
	world.rider.gallop = true
	world.timeless = true
	world.show_hour(float(spec.hour))
	game.riding_play = true
	game.touch.visible = true
	world.add_child(self)


func go() -> void:
	game.riding_play = false
	game.touch.release()
	game.touch.visible = false
	world.riding = false
	world.caravan.visible = true
	world.caravan.lead.visible = true
	world.rider.gallop = false
	world.timeless = false
	world.show_hour(-1.0)


func result() -> Dictionary:
	var list := []
	for id: int in runners:
		list.append({"id": id, "name": runners[id].name, "time": runners[id].time, "gate": runners[id].gate, "rank": rank(id)})
	list.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.rank < b.rank)
	return {"mode": "poyga", "list": list}


func renumber(old: int, new: int) -> void:
	runners[new] = runners[old]
	runners.erase(old)
