class_name Caravan
extends Node3D
## Everybody behind the leader. The rider leaves a trail; each camel walks on
## it, one rope's length after the other, so the line bends like a real one
## and nobody cuts a corner through a dune.

const ROPE := 4.7 # metres from camel to camel
const SHAFTS := 2.8 # and more behind a cart
const CRUMB := 0.8 # metres between two marks of the trail
const MOST := 19

var ground: Ground
var lead: Camel
var camels: Array[Camel] = []
var riders: Array[Person] = [] # the first on Oqbosh, each next one on the camel behind
var _seats: Array[Camel] = [] # the animal under each rider
var places := PackedVector2Array() # where each one is, for the shadows
var _back := PackedFloat32Array() # how far behind the leader each one walks
var _trail := PackedVector2Array() # newest first
var _speeds := PackedFloat32Array()
var _new := 0.0 # metres from the leader to the newest mark


func _init(land: Ground, leader: Node3D) -> void:
	ground = land
	lead = Camel.new("oqbosh", true)
	leader.add_child(lead)


## The caravan stands in line behind the leader, as if it had just come.
func gather(place: Vector2, way: float) -> void:
	_trail.clear()
	var back := -Vector2.from_angle(way)
	_new = 0.0
	for i in _marks():
		_trail.append(place + back * i * CRUMB)
	_put(0.0, Vector3.ZERO)


## What the leader rides: Oqbosh, or a horse in the other game.
func saddle(coat: String) -> void:
	if lead.coat == coat:
		return
	var under := lead.get_parent()
	for p in riders:
		p.get_parent().remove_child(p)
		p.queue_free()
	riders.clear()
	lead.queue_free()
	lead = Camel.new(coat, coat == "oqbosh")
	under.add_child(lead)


## `count` camels follow, the first `loaded` of them with bales.
func size_up(count: int, loaded: int) -> void:
	var list: Array = []
	for i in count:
		list.append([["oddiy", "toq", "oddiy"][i % 3], i < loaded])
	line_up(list)


## Who walks behind Oqbosh, in order: [[coat, loaded, with a cart?], ...].
func line_up(list: Array) -> void:
	list = list.slice(0, MOST)
	var same := 0
	while same < mini(list.size(), camels.size()) and camels[same].coat == list[same][0] and (camels[same].cart != null) == _wheels(list[same]):
		same += 1
	while camels.size() > same:
		if riders.size() > camels.size():
			riders.pop_back()
		camels.pop_back().queue_free()
	for i in range(same, list.size()):
		camels.append(Camel.new(list[i][0], false, _wheels(list[i])))
		add_child(camels[-1])
	places.resize(list.size())
	_speeds.resize(list.size())
	_back.resize(list.size())
	var far := 0.0
	for i in list.size():
		far += ROPE + (SHAFTS if i > 0 and camels[i - 1].cart else 0.0)
		_back[i] = far
		camels[i].carry(list[i][1])
	lead.carry(false)
	_put(0.0, Vector3.ZERO)


static func _wheels(entry: Array) -> bool:
	return entry.size() > 2 and entry[2]


func _marks() -> int:
	return int(((MOST + 1) * ROPE + 3 * SHAFTS) / CRUMB) + 4


## Who rides along: [[who, model], ...], the caravan leader first.
func crew(people: Array) -> void:
	var seats: Array[Camel] = [lead]
	seats.append_array(camels.filter(func(c: Camel) -> bool: return c.kind != "eshak" and c.cart == null))
	_seats = seats
	people = people.slice(0, seats.size())
	var same := people.size() == riders.size()
	for i in mini(people.size(), riders.size()):
		same = same and is_instance_valid(riders[i]) and riders[i].who == people[i][0]
	if same:
		return
	for r in riders:
		if is_instance_valid(r):
			r.get_parent().queue_free()
	riders.clear()
	for i in people.size():
		var p := Person.new(people[i][1])
		p.who = people[i][0]
		p.mount(seats[i])
		riders.append(p)


func rest(on: bool) -> void:
	for c in camels + [lead]:
		c.resting = on


func step(delta: float, place: Vector2, speed: float, eye: Vector3) -> void:
	if _trail.is_empty():
		return
	while _trail[0].distance_to(place) >= CRUMB:
		_trail.insert(0, _trail[0].move_toward(place, CRUMB))
	_new = _trail[0].distance_to(place)
	var keep := _marks()
	if _trail.size() > keep:
		_trail.resize(keep)
	lead.step(delta, speed, eye.distance_to(ground.spot(place)))
	for i in riders.size():
		var under := _seats[i]
		riders[i].ride(under.speed)
		riders[i].step(delta, eye.distance_to(ground.spot(place) if i == 0 else under.position))
	_put(delta, eye)


func _put(delta: float, eye: Vector3) -> void:
	if _trail.size() < 2 or camels.is_empty():
		return
	for i in camels.size():
		var at := _along(_back[i])
		var ahead := _along(_back[i] - 1.6)
		var behind := _along(_back[i] + (1.2 if camels[i].cart == null else 3.2))
		var way := (ahead - behind).angle()
		var now := places[i].distance_to(at) / delta if delta > 0.0 else 0.0
		_speeds[i] = lerpf(_speeds[i], minf(now, 12.0), 1.0 - exp(-8.0 * delta))
		places[i] = at
		var c := camels[i]
		c.position = ground.spot(at)
		var slope := ground.slope(at)
		c.rotation = Vector3(atan(slope.dot(Vector2.from_angle(way))) * 0.8, way - PI / 2.0, 0.0)
		if delta > 0.0:
			c.step(delta, _speeds[i], eye.distance_to(c.position))


## The point `far` metres behind the leader on the trail.
func _along(far: float) -> Vector2:
	var step_back := maxf(far - _new, 0.0) / CRUMB
	var i := clampi(int(step_back), 0, _trail.size() - 2)
	return _trail[i].lerp(_trail[i + 1], step_back - int(step_back))
