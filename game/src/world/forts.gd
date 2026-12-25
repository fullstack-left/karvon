class_name Forts
extends Node3D
## The player's own fort as it stands today: walls and houses are ready made
## for every step (tools/joylar.gd), who lives there comes from data/sahna.json
## ("qala_1" to "qala_5"), more of them the more people it has.

const NEAR := 210.0 # metres from the leader: they are there
const HIGH := 3.0 # metres over the ground, the eye that looks at the gate

var world: World
var site := ""
var step_now := 0
var life: Scenery
var _people := 0
var _coming: Array = [] # of the life: not yet there


func _init(land: World) -> void:
	world = land


## Call when a game begins, when it has grown, and when the caravan rides out.
func know(k: Karvon) -> void:
	site = k.fort.get("site", "")
	step_now = int(k.fort.get("step", 0))
	for id: String in k.world.qala.sites:
		world.places.raise(id, step_now if id == site else 0)
	if life and _people != int(k.fort.get("people", 0)):
		_drop()
	_people = int(k.fort.get("people", 0))


func front(id: String) -> float:
	return deg_to_rad(float(Plan.all().places[id].way))


func middle(id: String) -> Vector2:
	return world.places.map.places[id].pos


## Where one stands before the gate, looking at it: [place, way].
func before(id: String, far := 62.0) -> Array:
	var way := front(id)
	return [middle(id) + Vector2.from_angle(way) * far, way + PI]


## From in front and above, left of a window that stands on the right.
func show_gate(id: String) -> void:
	var way := front(id)
	var m := middle(id)
	world.gaze = m
	world.terrain.follow(m)
	world.places.follow(m, true)
	_live(id)
	var big := step_now >= 2 and id == site
	var from := world.ground.spot(m + Vector2.from_angle(way + 0.42) * (92.0 if big else 58.0)) + Vector3.UP * (38.0 if big else 17.0)
	var to := world.ground.spot(m) + Vector3.UP * 2.0 - from
	world.look(from, Vector2(atan2(to.y, Vector2(to.x, to.z).length()), atan2(-to.x, -to.z) - 0.27), 58.0)


func _live(id: String) -> void:
	if life or id != site or step_now < 1:
		return
	var spec: Dictionary = Scenery.book()["qala_%d" % step_now]
	life = Scenery.new(world, middle(id), front(id))
	add_child(life)
	_coming = spec.bor.filter(func(t: Dictionary) -> bool: return _people >= int(t.get("odamdan", 0)))
	if not world.riding: # a window looks at it: at once. On the ride one after the other, see step()
		life.fill({"bor": _coming})
		_coming = []


func _drop() -> void:
	if life:
		life.queue_free()
		life = null


func step(delta: float, eye: Vector3) -> void:
	if site == "":
		_drop()
		return
	var m := middle(site)
	if minf(world.rider.place.distance_to(m), world.gaze.distance_to(m) if world.gaze != Vector2.INF else INF) < NEAR:
		_live(site)
		if not _coming.is_empty() and Engine.get_process_frames() % 4 == 0:
			life.fill({"bor": [_coming.pop_front()]})
		life.step(delta, eye)
	else:
		_drop()
