class_name Rider
extends Node3D
## The caravan leader in the saddle: goes where the stick points, slower
## uphill, never into deep water or off the map. Knows nothing of buttons or
## screens; `steer` is the only thing the controls change.

const WALK := 5.0 # metres per second, docs/DUNYO.md
const RUN := 10.0
const GAIN := 4.0 # speeding up, metres per second each second
const BRAKE := 9.0
const TURN := 2.4 # radians per second at a walk
const DEEP := 0.35 # how deep the animal wades, metres
const CLIMB := 1.3 # how much a slope slows it down

signal stopped_by(what: String) # "suv", "chegara" or "hudud"

var ground: Ground
var edge: Rect2
var place := Vector2.ZERO # on the map: x east, y north
var heading := 0.0 # radians, 0 = east, counter-clockwise
var speed := 0.0
var steer := Vector2.ZERO # wanted direction on the map; length 0..1, over RUN_FROM runs
var top := WALK # as fast as the loaded caravan goes
var gallop := true # alone on a horse he may run
var gate := Callable() # says if a map position is open yet
var solid := Callable() # says if there is a wall at a map position
var model: Node3D # turned and tilted with the ground

const RUN_FROM := 0.85
var _blocked := ""


func _init(land: Ground, map_edge: Array) -> void:
	ground = land
	edge = Rect2(map_edge[0], map_edge[1], map_edge[2] - map_edge[0], map_edge[3] - map_edge[1])
	model = Node3D.new()
	add_child(model)


func put(pos: Vector2, way: float) -> void:
	place = pos
	heading = way
	speed = 0.0
	_stand(1.0)


func step(delta: float) -> void:
	var wish := steer.length()
	var goal := 0.0
	if wish > 0.05:
		goal = RUN if gallop and wish >= RUN_FROM else top * clampf(wish / 0.55, 0.35, 1.0)
		var off := angle_difference(heading, steer.angle())
		# Quick turns on the spot, wide ones at a gallop
		var rate := TURN * (1.6 if speed < 2.0 else (1.0 if speed < 7.0 else 0.75))
		heading = wrapf(heading + clampf(off, -rate * delta, rate * delta), -PI, PI)
		goal *= clampf(1.15 - absf(off) / PI, 0.25, 1.0)
	var way := Vector2.from_angle(heading)
	goal *= clampf(1.0 - CLIMB * ground.slope(place).dot(way), 0.5, 1.12)
	speed = move_toward(speed, goal, (GAIN if goal > speed else BRAKE) * delta)
	if speed > 0.01:
		_go(way, speed * delta)
	_stand(1.0 - exp(-8.0 * delta))


## One step ahead; along the bank or the edge when straight on is closed.
func _go(way: Vector2, far: float) -> void:
	var why := ""
	for turn: float in [0.0, 0.35, -0.35, 0.8, -0.8, 1.3, -1.3]:
		var next := place + way.rotated(turn) * far * cos(turn)
		var here := _closed(next)
		if here == "":
			place = next
			break
		if why == "":
			why = here
	if why != _blocked:
		_blocked = why
		if why != "":
			stopped_by.emit(why)


func _closed(pos: Vector2) -> String:
	if not edge.has_point(pos):
		return "chegara"
	if gate.is_valid() and not gate.call(pos + (pos - place).normalized() * 6.0) and gate.call(place):
		return "hudud"
	if solid.is_valid() and solid.call(pos) and not solid.call(place):
		return "devor"
	# Feel the ground a little ahead, so the head does not end up over the river
	var ahead := pos + (pos - place).normalized() * 1.5
	if ground.height(ahead) < Ground.WATER - DEEP and ground.height(ahead) <= ground.height(place):
		return "suv"
	return ""


## Stands on the ground, nose up when it climbs.
func _stand(ease_in: float) -> void:
	position = ground.spot(place)
	var tilt := ground.slope(place)
	var way := Vector2.from_angle(heading)
	var pitch := atan(tilt.dot(way)) * 0.8
	var roll := atan(tilt.dot(way.orthogonal())) * 0.45
	model.rotation.y = heading - PI / 2.0 # the models look towards -z
	model.rotation.x = lerp_angle(model.rotation.x, pitch, ease_in)
	model.rotation.z = lerp_angle(model.rotation.z, roll, ease_in)
