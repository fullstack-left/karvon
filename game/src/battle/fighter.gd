class_name Fighter
extends RefCounted
## One man in a battle: where he stands, what he is doing and how much he can
## still take. What he wants is decided by Battle; numbers: data/jang.json.

enum { FREE, WIND, REST, STAGGER, GUARD, DRAW, LIFT, DOWN, GONE }

const TURN := 11.0 # how fast he turns, 1/s
const SLASH := [["chop_1", 0.28], ["chop_2", 0.28], ["chop_3", 0.46]] # clip, seconds from its start to the blow

var body: Person
var kind := ""
var spec: Dictionary
var enemy := false
var hp := 1.0
var most := 1.0
var hurt := 1.0
var speed := 3.0
var place := Vector2.ZERO
var way := 0.0
var going := Vector2.ZERO # where he wants to walk, 0..1
var push := Vector2.ZERO # thrown back, metres per second
var state := FREE
var clock := 0.0 # seconds left in this state
var cool := 0.0 # seconds until the next blow
var swing := 0 # which of the three blows
var target: Fighter
var pack := -1 # the bale he is after or carries
var laden := false
var guard_age := 9.0 # seconds since the shield went up
var open_for := 0.0 # staggered so badly that a blow counts double
var shown := 0.0 # his bar is seen for so long
var down_for := 0.0
var fleeing := false
var side := 1.0 # goes round his man this way
var _sack: Node3D
var _bow: Node3D
var _blade: Node3D
var _shield: Node3D


func _init(what: String, numbers: Dictionary, model: String, foe: bool, tougher: float, stronger: float) -> void:
	kind = what
	spec = numbers
	enemy = foe
	most = spec.hp * tougher
	hp = most
	hurt = spec.hurt * stronger
	speed = spec.speed
	side = 1.0 if randf() < 0.5 else -1.0
	body = Person.new(model)
	body.scale = Vector3.ONE * float(spec.get("size", 1.0))
	if what == "hero":
		_blade = _hold("RightHandItem", "qilich_q", Vector3(PI, 0, 0))
		_shield = _hold("LeftHandItem", "qalqon_q", Vector3(-PI / 2.0, 0, 0))
	if what == "hero" or spec.get("bow", false):
		_bow = _hold("LeftHandItem", "kamon_q", Vector3(0, PI, 0))
		_bow.visible = what != "hero"
		_hold("UpperChest", "sadoq_q", Vector3(0.2, 0, 0.5), Vector3(0.05, 0.05, -0.17))


func _hold(bone: String, thing: String, turn: Vector3, at := Vector3.ZERO) -> Node3D:
	var hand := BoneAttachment3D.new()
	hand.bone_name = bone
	body.skeleton.add_child(hand)
	var m := Scenery._model(thing)
	m.rotation = turn
	m.position = at
	hand.add_child(m)
	return m


func alive() -> bool:
	return state < DOWN


## Can he be told to do something else now?
func ready() -> bool:
	return state == FREE or state == GUARD


func far(other: Fighter) -> float:
	return place.distance_to(other.place)


func faces(at: Vector2, half: float) -> bool:
	return absf(angle_difference(way, (at - place).angle())) < half


func look(at: Vector2) -> void:
	if at.distance_squared_to(place) > 0.01:
		way = (at - place).angle()


# --- what he does -----------------------------------------------------------

func begin(new_state: int, seconds: float) -> void:
	state = new_state
	clock = seconds
	if state != GUARD:
		guard_age = 9.0


## Lifts the blade; the blow falls when the clock runs out.
func swing_at(at: Vector2, seconds: float, blow: int) -> void:
	look(at)
	swing = blow
	begin(WIND, seconds)
	if seconds > SLASH[blow][1] + 0.08:
		body.play("tepa", 0.14)
	else:
		_slash(seconds)


func _slash(seconds: float) -> void:
	body._clip = "" # the same blow may come twice
	body.play(SLASH[swing][0], 0.05, SLASH[swing][1] / maxf(seconds, 0.05))


func draw_bow(at: Vector2, seconds: float) -> void:
	look(at)
	begin(DRAW, seconds)
	_arm(true)
	body._clip = ""
	body.play("otish", 0.08, 0.70 / seconds)


func _arm(bow: bool) -> void:
	if kind == "hero":
		_bow.visible = bow
		_blade.visible = not bow
		_shield.visible = not bow


func stagger(seconds: float, from: Vector2, force: float) -> void:
	push = (place - from).normalized() * force
	begin(STAGGER, seconds)
	_arm(false)
	body._clip = ""
	body.play("zarba", 0.05, 1.15 if seconds < 0.6 else 0.7)


func fall() -> void:
	state = DOWN
	_arm(false)
	body.play("yiqilish", 0.1, 1.2)
	unload()


## A bale on his back. Returns false if he had none.
func shoulder() -> void:
	laden = true
	_sack = Scenery._model("qoplar")
	_sack.scale = Vector3.ONE * 0.42
	_sack.position = Vector3(0, 1.28, 0.34)
	body.add_child(_sack)


func unload() -> void:
	laden = false
	if _sack:
		_sack.queue_free()
		_sack = null


# --- time -------------------------------------------------------------------

func step(delta: float, ground: Ground, eye: Vector3) -> void:
	clock -= delta
	cool -= delta
	shown -= delta
	open_for -= delta
	guard_age += delta
	if state == WIND and body._clip == "tepa" and clock <= SLASH[swing][1]:
		_slash(maxf(clock, 0.05))
	var pace := Vector2.ZERO
	if state == FREE or state == GUARD or (state == WIND and kind != "hero"):
		pace = going.limit_length(1.0) * speed * (0.38 if state == GUARD else (0.15 if state == WIND else (0.72 if laden else 1.0)))
	place += (pace + push) * delta
	push = push.move_toward(Vector2.ZERO, delta * 14.0)
	if state == FREE and pace.length() > 0.2 and target == null or state == FREE and kind == "hero" and pace.length() > 0.2 or fleeing and alive():
		way = lerp_angle(way, pace.angle(), 1.0 - exp(-TURN * delta))
	elif target != null and alive() and state != LIFT and state != STAGGER and kind != "hero":
		way = lerp_angle(way, (target.place - place).angle(), 1.0 - exp(-TURN * 0.8 * delta))
	if state == FREE:
		if laden and pace.length() > 0.2:
			body.play("yukli", 0.2, pace.length() / 2.6)
		elif pace.length() < 0.2 and enemy and target != null:
			body.play("yon", 0.25)
		elif pace.length() < 0.2 and kind != "hero":
			body.play("turish", 0.25)
		else:
			body.go(pace.length())
	elif state == GUARD:
		body.play("qalqon", 0.08)
	elif state == LIFT:
		body.play("qazish", 0.2, 1.4)
	elif state == DOWN:
		down_for += delta
	body.position = ground.spot(place) - Vector3.UP * maxf(0.0, down_for - 3.0) * 0.4
	body.rotation.y = way - PI / 2.0
	body.step(delta, eye.distance_to(body.position))
