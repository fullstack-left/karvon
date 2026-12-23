class_name Caravan
extends Node3D
## Everybody behind the leader. The rider leaves a trail; each camel walks on
## it, one rope's length after the other, so the line bends like a real one
## and nobody cuts a corner through a dune.

const ROPE := 4.7 # metres from camel to camel
const CRUMB := 0.8 # metres between two marks of the trail
const MOST := 19

var ground: Ground
var lead: Camel
var camels: Array[Camel] = []
var riders: Array[Person] = [] # the first on Oqbosh, each next one on the camel behind
var places := PackedVector2Array() # where each one is, for the shadows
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
	for i in int((MOST + 1) * ROPE / CRUMB) + 4:
		_trail.append(place + back * i * CRUMB)
	_put(0.0, Vector3.ZERO)


## `count` camels follow, the first `loaded` of them with bales.
func size_up(count: int, loaded: int) -> void:
	count = clampi(count, 0, MOST)
	while camels.size() < count:
		var c := Camel.new(["oddiy", "toq", "oddiy"][camels.size() % 3])
		camels.append(c)
		add_child(c)
		places.append(Vector2.ZERO)
		_speeds.append(0.0)
	while camels.size() > count:
		if riders.size() > camels.size():
			riders.pop_back()
		camels.pop_back().queue_free()
		places.remove_at(places.size() - 1)
		_speeds.remove_at(_speeds.size() - 1)
	for i in camels.size():
		camels[i].carry(i < loaded)
	lead.carry(false)
	_put(0.0, Vector3.ZERO)


## Who rides along: [[who, model], ...], the caravan leader first.
func crew(people: Array) -> void:
	var seats: Array[Camel] = [lead]
	seats.append_array(camels)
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
	var keep := int((MOST + 1) * ROPE / CRUMB) + 4
	if _trail.size() > keep:
		_trail.resize(keep)
	lead.step(delta, speed, eye.distance_to(ground.spot(place)))
	for i in riders.size():
		var pace := speed if i == 0 else _speeds[i - 1]
		riders[i].ride(pace)
		riders[i].step(delta, eye.distance_to(ground.spot(place if i == 0 else places[i - 1])))
	_put(delta, eye)


func _put(delta: float, eye: Vector3) -> void:
	if _trail.size() < 2 or camels.is_empty():
		return
	for i in camels.size():
		var at := _along((i + 1) * ROPE)
		var ahead := _along((i + 1) * ROPE - 1.6)
		var behind := _along((i + 1) * ROPE + 1.2)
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
