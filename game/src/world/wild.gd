class_name Wild
extends Node3D
## Gazelles that graze in the dry lands and run from the caravan, and a fox
## that crosses the way towards evening. Nobody's animals: they are only there
## to be seen. One draw call for a herd; the legs move in the shader.
## Meshes: manba/yovvoyi/yasa.py, then tools/yovvoyi.gd.

signal met(kind: String) # came near enough to be looked at

const REST := [35.0, 95.0] # seconds of riding between two meetings
const GONE := 170.0 # metres: out of sight for good
const TOWN := 170.0 # none so near to people
const KINDS := {
	"jayron": {"count": [4, 7], "fear": 40.0, "run": 14.0, "walk": 1.1, "stride": [1.0, 4.6], "side": [24.0, 46.0], "ahead": [95.0, 120.0],
		"spread": 8.0, "leap": 0.17, "bow": 1.05, "zones": ["qizilqum", "nasaf", "mirzachol", "ilonotti", "qalalar", "qarnob"]},
	"tulki": {"count": [1, 1], "fear": 24.0, "run": 8.0, "walk": 2.4, "stride": [0.55, 1.7], "side": [16.0, 26.0], "ahead": [70.0, 85.0],
		"spread": 0.0, "leap": 0.07, "bow": 0.7, "zones": []},
}

var world: World
var kind := ""
var herd: Array[Dictionary] = [] # {at, way, speed, step, bow, tone, wait, off}
var alarm := false
var _many := {} # kind -> MultiMeshInstance3D
var _left := 25.0
var _met := false


func _init(land: World) -> void:
	world = land
	for what: String in KINDS:
		var mesh: Mesh = load("res://assets/yovvoyi/%s.res" % what)
		var body: Dictionary = mesh.get_meta("tana")
		var paint := ShaderMaterial.new()
		paint.shader = preload("res://src/world/wild.gdshader")
		paint.set_shader_parameter("hip_z", Vector2(-body.bel[0], -body.bel[1]))
		paint.set_shader_parameter("hip_y", Vector2(body.son[0], body.son[1]))
		paint.set_shader_parameter("knee_y", Vector2(body.tizza[0], body.tizza[1]))
		paint.set_shader_parameter("neck", Vector3(-body.bosh[0], body.bosh[1], KINDS[what].bow))
		paint.set_shader_parameter("leap", KINDS[what].leap)
		var node := MultiMeshInstance3D.new()
		node.multimesh = MultiMesh.new()
		node.multimesh.transform_format = MultiMesh.TRANSFORM_3D
		node.multimesh.use_colors = true # without them the Compatibility renderer paints black
		node.multimesh.use_custom_data = true
		node.multimesh.mesh = mesh
		node.multimesh.instance_count = KINDS[what].count[1]
		node.material_override = paint
		node.cast_shadow = Quality.cast()
		node.custom_aabb = AABB(Vector3(-25, -8, -25), Vector3(50, 20, 50))
		node.visible = false
		_many[what] = node
		add_child(node)


func step(delta: float, seen: bool) -> void:
	visible = seen
	if delta <= 0.0:
		return
	if kind == "":
		_left -= delta
		if _left <= 0.0 and world.rider.speed > 1.0:
			_left = 4.0 # look again soon if this was no place for them
			for what: String in ["tulki", "jayron"] if world.clock.time > 55.0 and randf() < 0.6 else ["jayron", "tulki"]:
				if _fits(what) and gather(what):
					break
		return
	var spec: Dictionary = KINDS[kind]
	var near := INF
	for a in herd:
		near = minf(near, a.at.distance_to(world.rider.place))
	if near > GONE:
		leave()
		return
	if near < spec.fear * 1.5 and not _met:
		_met = true
		met.emit(kind)
	alarm = alarm or near < spec.fear
	for a in herd:
		_move(a, spec, delta, near < spec.fear * 1.5)
	_show()


## Down in the land ahead of the caravan. False if the ground does not suit.
func gather(what: String, at := Vector2.INF) -> bool:
	var spec: Dictionary = KINDS[what]
	var way := world.rider.heading
	if at == Vector2.INF:
		at = world.rider.place + Vector2.from_angle(way) * randf_range(spec.ahead[0], spec.ahead[1]) \
				+ Vector2.from_angle(way + PI / 2.0) * randf_range(spec.side[0], spec.side[1]) * [-1.0, 1.0].pick_random()
	if world.ground.height(at) < Ground.WATER + 0.6 or absf(world.ground.height(at + Vector2(6, 0)) - world.ground.height(at - Vector2(6, 0))) > 5.0:
		return false
	leave()
	kind = what
	var side := randf() * TAU
	for i in randi_range(spec.count[0], spec.count[1]):
		herd.append({"at": at + Vector2.from_angle(randf() * TAU) * sqrt(randf()) * spec.spread, "way": side + randf_range(-0.9, 0.9),
			"speed": 0.0, "step": randf(), "bow": 1.0 if what == "jayron" else 0.0, "tone": randf(), "wait": randf() * 5.0, "off": randf_range(-0.35, 0.35)})
	if what == "tulki": # it means to cross the way
		herd[0].way = (world.rider.place + Vector2.from_angle(way) * 60.0 - at).angle()
		herd[0].wait = 0.0
	_many[kind].visible = true
	_show()
	return true


func leave() -> void:
	if kind != "":
		_many[kind].visible = false
	kind = ""
	herd.clear()
	alarm = false
	_met = false
	_left = randf_range(REST[0], REST[1])


func _fits(what: String) -> bool:
	var map: Dictionary = world.places.map
	var zones: Array = KINDS[what].zones
	if world.storm.strength > 0.2 or (what == "jayron" and world.clock.night() > 0.4) or (what == "tulki" and world.clock.time > 20.0 and world.clock.time < 50.0):
		return false
	if not zones.is_empty() and not Land.zone(map, world.rider.place).id in zones:
		return false
	return map.places.values().all(func(p: Dictionary) -> bool: return p.pos.distance_to(world.rider.place) > TOWN)


func _move(a: Dictionary, spec: Dictionary, delta: float, alert: bool) -> void:
	var goal := 0.0
	var bow := 0.0
	var want: float = a.way
	var away: float = (a.at - world.rider.place).angle()
	if alarm:
		goal = spec.run
		# not straight away but past the caravan's shoulder, all to one side
		want = away + 0.5 * signf(angle_difference(world.rider.heading, away)) + a.off * 0.5
	elif alert and kind == "jayron":
		want = away + PI # they lift their heads and look
	elif kind == "tulki":
		goal = spec.walk
	else:
		a.wait -= delta
		bow = 1.0
		if a.wait < 0.0:
			goal = spec.walk
			bow = 0.35
			if a.wait < -2.0:
				a.wait = randf_range(3.0, 9.0)
				a.off = randf_range(-0.35, 0.35)
				a.way += a.off * 3.0
	if goal > 0.0:
		for turn: float in [0.0, 0.7, -0.7, 1.4, -1.4, 2.2, -2.2, PI]:
			if _dry(a.at + Vector2.from_angle(want + turn) * 4.0) and _dry(a.at + Vector2.from_angle(want + turn) * (6.0 + a.speed)):
				want += turn
				break
	a.way = rotate_toward(a.way, want, delta * (3.2 if alarm else 1.6))
	a.speed = move_toward(a.speed, goal, delta * (9.0 if alarm else 2.0))
	a.bow = move_toward(a.bow, bow, delta * (4.0 if alarm else 1.2))
	var next: Vector2 = a.at + Vector2.from_angle(a.way) * a.speed * delta
	if _dry(next) or not _dry(a.at):
		a.at = next
	else: # at the very bank: it turns where it stands
		a.speed = 0.0
	var gait := _gait(a, spec)
	a.step = fposmod(a.step + a.speed * delta / lerpf(spec.stride[0], spec.stride[1], clampf(gait - 1.0, 0.0, 1.0)), 1.0)


func _dry(at: Vector2) -> bool:
	return world.ground.height(at) > Ground.WATER + 0.2


static func _gait(a: Dictionary, spec: Dictionary) -> float:
	return clampf(a.speed / spec.walk, 0.0, 1.0) + smoothstep(spec.walk * 1.4, spec.run * 0.6, a.speed)


func _show() -> void:
	var node: MultiMeshInstance3D = _many[kind]
	node.position = world.ground.spot(herd[0].at)
	node.multimesh.visible_instance_count = herd.size()
	for i in herd.size():
		var a := herd[i]
		node.multimesh.set_instance_transform(i, Transform3D(Basis(Vector3.UP, a.way - PI / 2.0), world.ground.spot(a.at) - node.position))
		node.multimesh.set_instance_custom_data(i, Color(a.step, _gait(a, KINDS[kind]), a.bow, a.tone))
		node.multimesh.set_instance_color(i, Color.WHITE.darkened(a.tone * 0.18))


## One picture of them at this place, see Warm.
func pose(at: Vector2) -> void:
	for what: String in KINDS:
		_many[what].visible = at != Vector2.INF
		if at != Vector2.INF:
			_many[what].position = world.ground.spot(at)
			_many[what].multimesh.visible_instance_count = 1
			_many[what].multimesh.set_instance_transform(0, Transform3D.IDENTITY)
