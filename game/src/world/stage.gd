class_name Stage
extends Node3D
## Every scene is played out in the open land, not on a painted card: people
## step up to the caravan, sit down by the fire, draw their swords. The stage
## puts them there and finds the camera a place; the words are TalkScreen's.
##
## Angles are measured from the way the caravan looks, in the ground plane.

const EYE := 1.52
const OTHERS := [0.05, -0.62, 0.72, -1.2, 1.3] # where those who come to talk stand
const RING := [-1.15, -0.42, 0.42, 1.15, 0.0] # seats at the fire, seen from the camera
const ARC := [0.0, 0.17, -0.17, 0.34, -0.34, 0.5, -0.5] # the gang, its chief in front

var world: World
var cast := {} # who -> Person, those who talk
var gang: Array[Person] = []
var horses: Array[Camel] = [] # under them, until it comes to blades
var guards: Array[Person] = []
var folk: Array[Person] = [] # the people of the town the caravan is in
var fire: Fire
var scenery: Scenery # what an event looks like
var _late: Array[Callable] = [] # townspeople still to come, one in a frame
var open := false
var _place := Vector2.ZERO
var _way := 0.0
var _scene := 0 # a fight that was cut short must not go on in the next scene
var _lamp := OmniLight3D.new()
var _view: Array = [] # where the camera goes back to when nobody speaks


func _init(land: World) -> void:
	world = land
	_lamp.light_color = Color("#ffcf96")
	_lamp.omni_range = 7.0
	_lamp.visible = false
	add_child(_lamp)


func _process(delta: float) -> void:
	if not _late.is_empty():
		_late.pop_front().call()
	var eye := world.rig.camera.position
	for p: Person in cast.values() + gang + guards + folk:
		p.step(delta, eye.distance_to(p.global_position))
	for h in horses:
		h.step(delta, 0.0, eye.distance_to(h.position))
	if scenery != null:
		scenery.step(delta, eye)


## Somebody says something: he comes up if he is not here yet, and the camera
## turns to him. `model` is one of the files in assets/odam.
func speak(who: String, model: String) -> void:
	if fire != null:
		for other: String in cast:
			var p: Person = cast[other]
			p.talking = other == who
			p.play("otirish_gap" if other == who else "otirish")
		return
	if who == "":
		if not _view.is_empty() and open:
			_aim(_view[0], _view[1], _view[2], _view[3], _view[4])
		return
	_start()
	if not gang.is_empty() and who != "sanjar" and not cast.has(who):
		_face_rider()
		return
	if not cast.has("sanjar"):
		_enter("sanjar", "karvonboshi", _at(0.95, 1.75), _way)
	if not cast.has(who):
		var from: Vector2 = _at(0.95, 1.75)
		var turn: float = OTHERS[(cast.size() - 1) % OTHERS.size()]
		var spot := from + Vector2.from_angle(_way + turn) * 2.7
		_enter(who, model, spot, (from - spot).angle())
	for other: String in cast:
		var p: Person = cast[other]
		p.talking = other == who
		p.play(["gaplashish", "gaplashish_2"][hash(who) % 2] if other == who else "tinglash")
	_face(cast[who], -0.36 if who == "sanjar" else 0.42)


## Bargaining on the square: the merchant faces the player, the go-between holds
## out his hand. `mood` as in Person; `shaken`: they have agreed.
func bargain(model: String, mood: int, shaken: bool) -> void:
	_start()
	var spot := _at(1.9, 1.5)
	if not cast.has("savdo"):
		_clear_people(cast.values())
		cast.clear()
		_enter("savdo", model, spot, _way + PI)
		_enter("dallol", "chol" if model != "chol" else "usta", spot - Vector2.from_angle(_way + PI / 2.0) * 1.05 + Vector2.from_angle(_way) * 0.25, _way + PI - 0.75)
		cast.dallol.play("qol_berish", 0.0)
	var man: Person = cast.savdo
	man.mood = mood
	man.play("qol_berish" if shaken else ["qovush", "oylash", "sotish"][mood], 0.3)
	cast.dallol.mood = 2 if shaken else 1
	var eye := spot + Vector2.from_angle(_way + PI + 0.16) * 2.15
	_aim(eye, 1.58, man.position + Vector3.UP * 1.50, 40.0, 0.2)
	world.look(world.rig.camera.position, Vector2(world.rig.camera.rotation.x, world.rig.camera.rotation.y - 0.27), 40.0) # the words stand on the right


## The evening: a fire in front of the first camel, everybody round it.
func camp(people: Array) -> void:
	clear()
	_start()
	fire = Fire.new()
	var middle := _at(6.2, 0.0)
	fire.position = world.ground.spot(middle)
	add_child(fire)
	for i in mini(people.size(), RING.size()):
		var spot := middle + Vector2.from_angle(_way + PI + RING[i]) * 1.75
		var p := _enter(people[i][0], people[i][1], spot, (middle - spot).angle())
		p.play("otirish", 0.0)
	_aim(middle + Vector2.from_angle(_way + 0.3) * 5.4, 1.35, world.ground.spot(middle) + Vector3.UP * 0.75, 46.0, 0.16)


## Something lies, stands or comes along on the road: `id` in data/sahna.json.
func dress(id: String) -> void:
	var spec: Dictionary = Scenery.book()[id]
	clear()
	_start()
	scenery = Scenery.new(world, _place, _way)
	add_child(scenery)
	scenery.fill(spec)
	for r in world.caravan.riders:
		r.away = r.who != "" and r.who in scenery.ours()
	if spec.get("karvon_yotadi"):
		world.caravan.rest(true)
	if spec.has("soat"):
		world.show_hour(spec.soat)
	else:
		_daylight()
	var from: Array = spec.kamera
	var to: Array = spec.qarash
	_aim(_at(from[0], from[1]), from[2], world.ground.spot(_at(to[0], to[1])) + Vector3.UP * to[2], spec.get("kenglik", 46.0), spec.get("yuqori", 0.3))


## The yard of the father's inn; people may step up and talk in front of it.
func watch_home(id: String) -> void:
	clear()
	_start()
	var spec: Dictionary = Scenery.book()[id]
	var from: Array = spec.kamera
	var to: Array = spec.qarash
	var h := world.home
	_view = [h.at(from[0], from[1]), from[2], world.ground.spot(h.at(to[0], to[1])) + Vector3.UP * to[2], spec.get("kenglik", 46.0), spec.get("yuqori", 0.3)]
	_aim(_view[0], _view[1], _view[2], _view[3], _view[4])


## Dust on the horizon: `count` riders are coming.
func horizon(count: int) -> void:
	clear()
	_start()
	scenery = Scenery.new(world, _place, _way)
	add_child(scenery)
	_daylight()
	scenery.riders(count)
	_aim(_at(-3.4, 2.5), 2.9, world.ground.spot(_at(60.0, -2.5)) + Vector3.UP * 1.6, 24.0, 0.42)


## The rules are asked when the sun goes down, so nearly everything on the road
## would be seen in the last red light. It is shown an hour earlier.
func _daylight() -> void:
	if world.clock.sun().y < 0.3:
		world.show_hour(66.0)


## Does a fire crackle in this scene?
func burning() -> bool:
	return fire != null or scenery != null and scenery.near_fire


## Riders bar the way: `count` of them, the chief a step ahead.
func block(count: int, chief: String) -> void:
	if not gang.is_empty():
		return
	clear()
	_start()
	_daylight()
	for i in mini(count, ARC.size()):
		var spot := _at(0.0, 0.0) + Vector2.from_angle(_way + ARC[i]) * (8.0 if i == 0 else 9.4 + 0.5 * (i % 2))
		var model := chief if i == 0 else ["qaroqchi", "qaroqchi_2"][i % 2] as String
		var horse := Camel.new("ot_oq" if i == 0 and chief == "qora_bori" else ["ot_qora", "ot_jiyron"][i % 3 / 2])
		horse.position = world.ground.spot(spot)
		horse.rotation.y = _way + PI / 2.0 + [0.0, 0.25, -0.2, 0.1][i % 4]
		add_child(horse)
		horses.append(horse)
		var rider := Person.new(model)
		rider.mount(horse)
		gang.append(rider)
	_aim(_at(-2.2, 2.9), 2.5, world.ground.spot(_at(8.6, 0.0)) + Vector3.UP * 1.7, 44.0, 0.3)


## Blades, in three parts. First they run together and stand face to face.
func charge(ours: int) -> void:
	_start()
	_clear_people(cast.values())
	cast.clear()
	_dismount()
	for i in clampi(ours, 1, 4):
		guards.append(_person(["qoriqchi", "qoriqchi_2"][i % 2], _at(3.0 - 0.3 * (i % 2), [-0.95, 1.25, -2.3, 2.6][i]), _way))
	_aim(_at(4.4, 6.6), 1.5, world.ground.spot(_at(5.0, 0.0)) + Vector3.UP * 1.05, 46.0, 0.0)
	var run := create_tween().set_parallel()
	for i in gang.size():
		gang[i].play("yugurish", 0.15, 1.2)
		gang[i].rotation.y = (_way + PI) - PI / 2.0
		run.tween_property(gang[i], "position", world.ground.spot(_at(4.8 if i == 0 else 5.9 + 0.35 * (i % 2) + (1.2 if i > 3 else 0.0), _lane(i) * 1.45)), _pace(0.95 + 0.12 * (i % 3)))
	for g in guards:
		g.play("himoya", 0.2, 0.8)
	var scene := _scene
	await run.finished
	if scene == _scene:
		_over_shoulder()


## The first stands in the middle, the others to his right and left in turn.
static func _lane(i: int) -> float:
	return ceilf(i / 2.0) * (1.0 if i % 2 == 1 else -1.0)


## The chief as the first guard sees him.
func _over_shoulder() -> void:
	_aim(_at(1.45, 0.42), 1.66, gang[0].position + Vector3.UP * 1.12, 42.0, 0.2)


## The chief shows what he is about to do; the others only wait.
func tell(move: String) -> void:
	_over_shoulder()
	gang[0].play(move, 0.16)
	for i in range(1, gang.size()):
		gang[i].play("chekin" if i % 2 == 1 else "yon", 0.4, 0.8)
	for g in guards:
		g.play("turish", 0.3)


## What came of it: `how` is 1 when the guard had read him, -1 when he had not.
func reply(move: String, answer: String, how: int) -> void:
	var chief := gang[0]
	var man := guards[0]
	if how == 0:
		man.play("himoya", 0.1, 1.3)
	else:
		man.play({"qalqon": "himoya", "saf": "himoya", "hamla": "hujum"}[answer], 0.1, 1.5)
	if move != "chekin":
		chief.play("hujum", 0.08, 1.6)
	var scene := _scene
	await _wait(0.35)
	if scene != _scene:
		return
	if how > 0:
		chief.play("zarba", 0.06)
	elif how < 0:
		man.play("zarba", 0.06)
	await _wait(0.55)


## The last blows. Waits until it is over; `won` says who is still standing.
func decide(won: bool) -> void:
	_aim(_at(4.4, 6.6), 1.5, world.ground.spot(_at(5.0, 0.0)) + Vector3.UP * 1.05, 46.0, 0.0)
	var scene := _scene
	for i in gang.size():
		gang[i].play("hujum", 0.12, 1.1 + 0.15 * (i % 2))
	for i in guards.size():
		guards[i].play("zarba", 0.1, 1.0, "himoya")
	await _wait(0.9)
	if scene != _scene:
		return
	var fall := gang if won else guards
	for i in fall.size():
		if won or i % 2 == 0:
			fall[i].play("yiqilish", 0.12, 1.15)
		await _wait(0.16)
		if scene != _scene:
			return
	await _wait(1.5)


## Down from the horses; those stay behind their riders.
func _dismount() -> void:
	for i in gang.size():
		var on := horses[i]
		var p := _person(gang[i].model, Vector2(on.position.x, -on.position.z) - Vector2.from_angle(_way) * 1.2, _way + PI)
		gang[i].queue_free()
		gang[i] = p


## Sellers behind their stalls, some buyers in front, others where the plan
## puts them.
func fill_square(plan: Plan) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(plan.id)
	for piece: Dictionary in plan.pieces:
		if not piece.model.begins_with("rasta"):
			continue
		var front := Vector2.from_angle(piece.way)
		_late.append(_settle.bind(["savdogar", "savdogar_2", "usta"][rng.randi() % 3], "sotish", piece.at - front * 0.9, piece.way))
		if rng.randf() < 0.6:
			_late.append(_settle.bind(["ayol", "savdogar_2", "dehqon", "savdogar", "ayol"][rng.randi() % 5], "gaplashish" if rng.randf() < 0.5 else "turish",
					piece.at + front * 2.3 + front.orthogonal() * rng.randf_range(-0.8, 0.8), piece.way + PI))
	for p: Array in plan.spec.get("folk", []):
		_late.append(_settle.bind(p[0], p[1], plan.spot(p[2], p[3]), plan.way + deg_to_rad(p[4])))


func _settle(model: String, clip: String, at: Vector2, way: float) -> void:
	var p := _person(model, at, way)
	p.play(clip, 0.0)
	p.player.seek(randf() * p.player.current_animation_length)
	folk.append(p)


func empty_square() -> void:
	_late.clear()
	_clear_people(folk)
	folk.clear()


func clear() -> void:
	if not open:
		return
	open = false
	_view = []
	_scene += 1
	_clear_people(cast.values() + gang + guards)
	for h in horses:
		h.queue_free()
	horses.clear()
	cast.clear()
	gang.clear()
	guards.clear()
	if fire:
		fire.queue_free()
		fire = null
	if scenery != null:
		scenery.queue_free()
		scenery = null
		world.caravan.rest(false)
	world.show_hour(-1.0)
	_lamp.visible = false
	for r in world.caravan.riders:
		r.away = false
	world.unlook()


# --- putting things in their place ------------------------------------------

func _start() -> void:
	if open:
		return
	open = true
	_place = world.rider.place
	_way = world.rider.heading


## `ahead` and `right` of the first camel, metres.
func _at(ahead: float, right: float) -> Vector2:
	return _place + Vector2.from_angle(_way) * ahead + Vector2.from_angle(_way - PI / 2.0) * right


func _enter(who: String, model: String, spot: Vector2, way: float) -> Person:
	var p := _person(model, spot, way)
	cast[who] = p
	for r in world.caravan.riders:
		if r.who == who:
			r.away = true
	return p


func _person(model: String, spot: Vector2, way: float) -> Person:
	var p := Person.new(model)
	p.position = world.ground.spot(spot)
	p.rotation.y = way - PI / 2.0
	add_child(p)
	return p


func _clear_people(list: Array) -> void:
	for p: Person in list:
		p.queue_free()


## A close picture of one of them, from `side` radians off his nose.
func _face(p: Person, side: float) -> void:
	var at := Vector2(p.position.x, -p.position.z)
	var nose := p.rotation.y + PI / 2.0
	_aim(at + Vector2.from_angle(nose + side) * 2.15, EYE - 0.06, p.position + Vector3.UP * EYE, 37.0, 0.36)


## The chief in the saddle, from a little below.
func _face_rider() -> void:
	var at := Vector2(horses[0].position.x, -horses[0].position.z)
	_aim(at - Vector2.from_angle(_way + 0.35) * 4.2, 1.7, horses[0].position + Vector3.UP * 2.2, 36.0, 0.3)


## Camera at `spot`, `tall` metres over the ground, with `target` at `up` of
## the way from the middle of the screen to its top: below are the words.
func _aim(spot: Vector2, tall: float, target: Vector3, angle: float, up: float) -> void:
	var from := world.ground.spot(spot) + Vector3.UP * tall
	var to := target - from
	var pitch := atan2(to.y, Vector2(to.x, to.z).length()) - atan(up * tan(deg_to_rad(angle) / 2.0))
	world.look(from, Vector2(pitch, atan2(-to.x, -to.z)), angle)
	_lamp.visible = fire == null and world.hour.sun().y < 0.02
	_lamp.position = from + Vector3.UP * 0.7
	_lamp.light_energy = 1.1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(_pace(seconds)).timeout


## Without a screen nobody watches: the tests need not wait.
static func _pace(seconds: float) -> float:
	return seconds * (0.05 if DisplayServer.get_name() == "headless" else 1.0)
