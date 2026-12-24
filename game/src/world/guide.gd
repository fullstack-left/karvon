class_name Guide
extends Node3D
## The hired man who rides in front. He keeps to the road; the caravan leader
## follows him by himself, second in the line, and the player only watches. A
## thumb on the stick takes the reins back, letting go gives them away again.

const AHEAD := 6.4 # metres in front of Oqbosh
const LOOK := 11.0 # the point the leader rides at
const LOST := 260.0 # so far from the road he does not know the way

var world: World
var line := PackedVector2Array() # from here to the gate
var horse: Camel
var man: Person
var active := false
var _along := 0.0


func _init(land: World) -> void:
	world = land
	visible = false


## `way` leads to where the trip goes; `model` is a file of assets/odam.
func start(way: PackedVector2Array, who: String, model: String) -> void:
	stop()
	line = way
	horse = Camel.new("ot_saman" if who == "oytoldi" else "ot_jiyron")
	add_child(horse)
	man = Person.new(model)
	man.who = who
	man.mount(horse)
	_along = Land.nearest(line, world.rider.place).along + AHEAD
	active = true
	step(0.0, true)


func stop() -> void:
	active = false
	visible = false
	if horse:
		horse.queue_free()
		horse = null
		man = null


## What the leader's stick would have to say to follow.
func steer() -> Vector2:
	var near := Land.nearest(line, world.rider.place)
	if near.far > LOST:
		return Vector2.ZERO
	var to := Land.point(line, near.along + LOOK) - world.rider.place
	return to.normalized() * 0.56


func step(delta: float, seen: bool) -> void:
	if not active:
		return
	visible = seen
	var before := _along
	# He waits for a caravan that lags, and hurries when it catches up
	var goal: float = Land.nearest(line, world.rider.place).along + AHEAD
	_along = goal if delta <= 0.0 or absf(goal - _along) > 60.0 else move_toward(_along, maxf(goal, _along - 2.0 * delta), (world.rider.speed * 1.25 + 0.6) * delta)
	var at := Land.point(line, _along)
	var ahead := Land.point(line, _along + 1.5)
	if ahead.distance_to(at) > 0.2:
		var way := (ahead - at).angle() - PI / 2.0
		horse.rotation.y = way if delta <= 0.0 else lerp_angle(horse.rotation.y, way, 1.0 - exp(-4.0 * delta))
	horse.position = world.ground.spot(at)
	var pace := absf(_along - before) / delta if delta > 0.0 else 0.0
	var far := world.rig.camera.position.distance_to(horse.position)
	horse.step(delta, pace, far)
	man.ride(pace)
	man.step(delta, far)
