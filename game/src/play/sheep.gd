class_name SheepPlay
extends Play
## Three sheep of the shepherd of Qarnob. They walk away from whoever comes
## near, and that is the whole secret: come from behind, and they go home.

const COUNT := 3
const FEAR := 9.0 # metres
const FAST := 6.4 # the rider alone
const RUN := 7.4 # a sheep with the camel at its heels: nobody rides it down
const FOLD := 4.6 # inside of this it is at home
const LEG := 0.48

var _fold := Vector2.ZERO
var _sheep: Array = [] # {node, legs, at, way, speed, home, time}
var _fence: Node3D
var _count: Label
var _face := Control.new()
var _time := 0.0


func begin() -> void:
	var world := game.world
	world.stage.clear()
	world.unlook()
	world.caravan.visible = false
	world.rider.top = FAST
	game.riding_play = true
	var here := world.rider.place
	var way := world.rider.heading
	_fold = _dry(here + Vector2.from_angle(way) * 17.0, 9.0)
	_fence = Scenery._model("qora")
	_fence.position = world.ground.spot(_fold)
	_fence.rotation.y = (here - _fold).angle() - PI / 2.0
	world.add_child(_fence)
	for i in COUNT:
		var at := _dry(_fold + Vector2.from_angle(way + [0.15, 1.25, -1.1][i] + randf_range(-0.2, 0.2)) * randf_range(30.0, 42.0), 4.0)
		_sheep.append(_new_sheep(at))
	task(Loc.t("oyin.qoy"))


## A place near `at` where a sheep can stand.
func _dry(at: Vector2, step: float) -> Vector2:
	for i in 24:
		var p := at + Vector2.from_angle(i * 2.4) * step * i / 6.0
		if game.world.ground.height(p) > Ground.WATER + 0.5 and not game.world.places.solid(p):
			return p
	return at


func _new_sheep(at: Vector2) -> Dictionary:
	var body := Scenery._model("qoy")
	var legs: Array[Node3D] = []
	for i in 4:
		var leg := Scenery._model("qoy_oyoq")
		leg.position = Vector3([-0.14, 0.14][i % 2], LEG, [-0.26, 0.30][i / 2])
		body.add_child(leg)
		legs.append(leg)
	game.world.add_child(body)
	return {"node": body, "legs": legs, "at": at, "way": randf() * TAU, "speed": 0.0, "home": false, "time": randf() * 9.0, "scared": 0.0}


func leave() -> void:
	game.world.caravan.visible = true
	_fence.queue_free()
	for s: Dictionary in _sheep:
		s.node.queue_free()


func dress() -> void:
	_face.set_anchors_preset(Control.PRESET_FULL_RECT)
	_face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_face.draw.connect(_draw_signs)
	add_child(_face)
	_count = Kit.small(Kit.label("0 / %d" % COUNT, "RaqamKatta", HORIZONTAL_ALIGNMENT_CENTER), 54) as Label
	_count.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_count)
	_count.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_count.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_count.position.y = 96


func tick(delta: float) -> void:
	_time += delta
	_face.queue_redraw()
	var home := 0
	for s: Dictionary in _sheep:
		_step(s, delta)
		home += int(s.home)
	_count.text = "%d / %d" % [home, COUNT]
	if home == COUNT:
		says(Loc.t("oyin.qoy_bitdi"), Kit.YELLOW)
		end(GOOD)


func _step(s: Dictionary, delta: float) -> void:
	var rider := game.world.rider.place
	var at: Vector2 = s.at
	var far := at.distance_to(rider)
	var goal := 0.0
	var way: float = s.way
	s.time += delta
	if s.home: # it stands where the others stand
		if at.distance_to(_fold) > 2.2:
			way = at.direction_to(_fold).angle()
			goal = 0.9
	elif far < FEAR:
		s.scared = 1.2
		# Straight away from him, a little towards the gate when that is almost the same way
		var off := rider.direction_to(at)
		var gate := at.direction_to(_fold)
		way = (off + gate * (1.1 if off.dot(gate) > 0.25 else 0.0)).angle()
		goal = lerpf(1.6, RUN, pow(1.0 - far / FEAR, 1.4))
	elif s.scared > 0.0:
		s.scared -= delta
		goal = 1.4
	elif fmod(s.time, 7.0) > 5.2: # it looks for a better tuft
		way += 0.5 * delta * sin(s.time)
		goal = 0.5
	s.way = lerp_angle(s.way, way, 1.0 - exp(-5.0 * delta))
	s.speed = move_toward(s.speed, goal, 7.0 * delta)
	var next: Vector2 = at + Vector2.from_angle(s.way) * s.speed * delta
	if game.world.ground.height(next) > Ground.WATER + 0.3 and next.distance_to(_fold) < 75.0:
		s.at = next
	else:
		s.way += PI * 0.7
	if not s.home and s.at.distance_to(_fold) < FOLD:
		s.home = true
		Sound.play("tovush/qongiroq_kichik_1", 0.8)
		says(Loc.t("oyin.qoy_kirdi"), Color("#9BE8A6"), 1.6)
	_pose(s, delta)


func _pose(s: Dictionary, delta: float) -> void:
	var node: Node3D = s.node
	s.time += s.speed * delta * 1.2
	var step: float = s.time * 7.0
	var swing := clampf(s.speed / 1.5, 0.0, 1.0) * 0.55
	node.position = game.world.ground.spot(s.at) + Vector3.UP * absf(sin(step)) * 0.05 * swing
	node.rotation = Vector3(0.05 * sin(step * 2.0) * swing, s.way - PI / 2.0, 0.03 * sin(step))
	for i in 4:
		s.legs[i].rotation.x = sin(step + [0.0, PI, PI, 0.0][i]) * swing


## Where the strays are, for those behind one's back, and where the fold is.
func _draw_signs() -> void:
	var cam := game.world.rig.camera
	for s: Dictionary in _sheep:
		if not s.home:
			_sign(cam, s.node.position + Vector3.UP * 1.7, Kit.LIGHT, 11.0)
	if _fence != null:
		_sign(cam, _fence.position + Vector3.UP * 3.0, Kit.YELLOW, 15.0 + 3.0 * sin(_time * 4.0))


func _sign(cam: Camera3D, at: Vector3, tone: Color, big: float) -> void:
	var room := Rect2(Vector2.ZERO, size).grow(-46.0)
	var spot := cam.unproject_position(at)
	if cam.is_position_behind(at):
		spot = Vector2(size.x - spot.x, size.y)
	spot = spot.clamp(room.position, room.end)
	_face.draw_colored_polygon(PackedVector2Array([spot, spot + Vector2(-big, -big * 1.4), spot + Vector2(big, -big * 1.4)]), tone)
	_face.draw_polyline(PackedVector2Array([spot, spot + Vector2(-big, -big * 1.4), spot + Vector2(big, -big * 1.4), spot]), Kit.DARK, 3.0, true)
