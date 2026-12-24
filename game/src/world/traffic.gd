class_name Traffic
extends Node3D
## Others on the same road: a caravan from where one is going, a farmer with
## his donkeys, a cart, a rider in a hurry. Everybody keeps to his own side.
## Who comes close is greeted once, and what he says is up to the game.
##
## The parties are made once and wait out of sight, so that nothing is built
## while the caravan moves.

signal met(kind: String)

const AHEAD := 178.0 # metres down the road where they come out of the dust
const BEHIND := -46.0 # and where one who is faster catches up from
const GONE := 125.0 # so far behind, or beside, nobody looks for them
const GREET := 15.0
const SIDE := 4.4 # metres from the middle of the road
const GATES := 150.0 # nobody appears so close to a town
const REST := [24.0, 60.0] # seconds between two parties
const KINDS := {
	"karvon": {"beasts": [["toq", true], ["oddiy", true], ["oddiy", true]], "riders": {0: "savdogar_2", 2: "dehqon"}, "speed": 1.7},
	"dehqon": {"beasts": [["eshak_kulrang", true], ["eshak_qongir", true]], "walks": "dehqon", "speed": 1.35},
	"arava": {"beasts": [["ot_jiyron", true, true]], "speed": 1.9},
	"otliq": {"beasts": [["ot_saman", false]], "riders": {0: "savdogar"}, "speed": 7.6, "same_way": true},
	"cholpon": {"beasts": [["eshak_qongir", false]], "walks": "chol", "speed": 1.1},
}
const GAP := {"tuya": 4.7, "ot": 4.0, "eshak": 2.7}

var world: World
var line := PackedVector2Array() # the road under the caravan, from its gate to the next
var now: Dictionary = {} # the party on the road
var animals: Array[Camel] = [] # those of it, for the shadows
var _all := {} # kind -> party
var _order: Array = []
var _left := 0.0
var _length := 0.0


func _init(land: World) -> void:
	world = land


## The caravan is on this road now. The first one comes soon.
func start(road: PackedVector2Array) -> void:
	stop()
	line = road
	_length = Land.length(line)
	_left = 9.0


func stop() -> void:
	line = PackedVector2Array()
	_send_home()


## All of them, made ahead of time.
func warm() -> void:
	for kind: String in KINDS:
		_party(kind)


## `seen`: no scene is played on the road at this moment.
func step(delta: float, seen: bool) -> void:
	visible = seen
	if line.size() < 2 or delta <= 0.0:
		return
	if now.is_empty():
		_left -= delta
		if _left <= 0.0:
			_come()
		return
	now.along += now.way * now.speed * delta
	_stand(delta)
	var far := world.rider.place.distance_to(now.at)
	if far < GREET and not now.greeted:
		now.greeted = true
		if now.walker != null:
			now.walker.play("salom", 0.2, 1.0, "yurish")
		met.emit(now.kind)
	var passed: float = (now.along - _here().along) * now.way
	if far > GONE and passed > 0.0 or far > AHEAD + 60.0 or now.along < -20.0 or now.along > _length + 20.0:
		_send_home()
		_left = randf_range(REST[0], REST[1])


func _here() -> Dictionary:
	return Land.nearest(line, world.rider.place)


func _come() -> void:
	var here := _here()
	_left = 6.0 # if not now, then a little later
	if here.far > 40.0 or world.clock.night() > 0.6:
		return
	if _order.is_empty():
		_order = KINDS.keys()
		_order.shuffle()
	var kind: String = _order[-1]
	var same: bool = KINDS[kind].get("same_way", false)
	var from: float = here.along + (BEHIND if same else AHEAD)
	if from > _length - GATES or from < GATES or same and _length - here.along < 420.0:
		return
	_order.pop_back()
	now = _party(kind)
	now.merge({"along": from, "way": 1.0 if same else -1.0, "greeted": false}, true)
	now.node.visible = true
	animals = now.animals
	_stand(0.0)


func _send_home() -> void:
	if not now.is_empty():
		now.node.visible = false
	now = {}
	animals = []


## Everybody in his place, one behind the other.
func _stand(delta: float) -> void:
	var eye := world.rig.camera.position
	var back := 0.0
	for i in now.animals.size():
		var a: Camel = now.animals[i]
		var spot := _spot(now.along - now.way * back)
		if i == 0:
			now.at = spot[0]
		a.position = world.ground.spot(spot[0])
		a.rotation.y = spot[1] if delta <= 0.0 else lerp_angle(a.rotation.y, spot[1], 1.0 - exp(-3.0 * delta))
		a.step(delta, now.speed, eye.distance_to(a.position))
		back += GAP[a.kind]
	for p: Person in now.riders:
		p.ride(now.speed)
		p.step(delta, eye.distance_to(p.global_position))
	if now.walker != null:
		var spot := _spot(now.along + now.way * 1.6, 0.7)
		var p: Person = now.walker
		p.position = world.ground.spot(spot[0])
		p.rotation.y = spot[1]
		if p._clip != "salom" or p.player.current_animation == "yurish":
			p.go(now.speed)
		p.step(delta, eye.distance_to(p.position))


## [where, how turned] at `along`, on the right hand of who goes there.
func _spot(along: float, more := 0.0) -> Array:
	var here := Land.point(line, along)
	var dir: Vector2 = (Land.point(line, along + 3.0) - Land.point(line, along - 3.0)).normalized() * now.way
	return [here - dir.orthogonal() * (SIDE + more) * _hand(), dir.angle() - PI / 2.0]


## Vector2.orthogonal turns to the side that is left on a map with y to the north.
static func _hand() -> float:
	return 1.0 if Vector2.RIGHT.orthogonal().y > 0.0 else -1.0


func _party(kind: String) -> Dictionary:
	if _all.has(kind):
		return _all[kind]
	var spec: Dictionary = KINDS[kind]
	var node := Node3D.new()
	node.visible = false
	add_child(node)
	var beasts: Array[Camel] = []
	var riders: Array[Person] = []
	for b: Array in spec.beasts:
		var a := Camel.new(b[0], false, b.size() > 2)
		node.add_child(a)
		a.carry(b[1])
		beasts.append(a)
	for i: int in spec.get("riders", {}):
		var p := Person.new(spec.riders[i])
		p.mount(beasts[i])
		riders.append(p)
	var walker: Person = null
	if spec.has("walks"):
		walker = Person.new(spec.walks)
		node.add_child(walker)
	_all[kind] = {"kind": kind, "node": node, "animals": beasts, "riders": riders, "walker": walker, "speed": spec.speed, "at": Vector2.ZERO}
	return _all[kind]
