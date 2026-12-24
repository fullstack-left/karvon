class_name TrackPlay
extends Play
## A child's steps in the sand. The wind has wiped some of them away: then one
## has to ride on the way they pointed and find the next. Before the dark.

const SECONDS := 78.0
const PACE := 0.62 # metres between two steps
const FOUND := 7.5
const LOST := 26.0 # metres beside the trail
const LEGS := 3
const FAST := 6.4 # metres per second: he rides alone, without the caravan

var _line := PackedVector2Array()
var _long := 0.0
var _left := SECONDS
var _steps: MultiMeshInstance3D
var _child: Person
var _said := 0.0
var _face := Control.new()


func _init(owner_game: Game) -> void:
	super(owner_game)
	skipped = BAD


func begin() -> void:
	var world := game.world
	world.stage.clear()
	world.unlook()
	world.caravan.visible = false
	world.rider.top = FAST
	game.riding_play = true
	_lay()
	_print()
	_child = Person.new("dehqon", "holsiz")
	_child.scale = Vector3.ONE * 0.6
	_child.position = world.ground.spot(_line[-1])
	world.add_child(_child)
	task(Loc.t("oyin.iz"))


func leave() -> void:
	game.world.caravan.visible = true
	_steps.queue_free()
	_child.queue_free()


func dress() -> void:
	_face.set_anchors_preset(Control.PRESET_FULL_RECT)
	_face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_face.draw.connect(func() -> void: burn(_face, Vector2(size.x / 2.0 - 220.0, 112.0), 440.0, _left / SECONDS))
	add_child(_face)


## Three bows over land where one can ride.
func _lay() -> void:
	var world := game.world
	var from := world.rider.place + Vector2.from_angle(world.rider.heading) * 7.0
	for attempt in 40:
		_line = PackedVector2Array([from])
		var way := world.rider.heading + randf_range(-0.5, 0.5) + (attempt / 8) * 0.8
		var bend := 0.0
		for i in 68:
			if i % 23 == 0:
				bend = randf_range(0.018, 0.045) * [-1.0, 1.0].pick_random()
			way += bend
			_line.append(_line[-1] + Vector2.from_angle(way) * 2.6)
		var dry := true
		for p in _line:
			dry = dry and world.ground.height(p) > Ground.WATER + 0.5 and world.rider._closed(p) == "" and not world.places.solid(p)
		if dry:
			break
	_long = Land.length(_line)


## Every step a small dark hollow. Gaps where the wind has been.
func _print() -> void:
	var spots: Array[Transform3D] = []
	var gone := 0.0
	var side := 1.0
	while gone < _long - 1.5:
		var part := gone / _long * LEGS
		var blown := fmod(part, 1.0) > 0.78 and part < LEGS - 0.5
		if not blown:
			var at := Land.point(_line, gone)
			var dir := (Land.point(_line, gone + 0.5) - Land.point(_line, maxf(gone - 0.5, 0.0))).normalized()
			at += dir.orthogonal() * 0.13 * side
			var up := _normal(at)
			var ahead := (Vector3(dir.x, 0, -dir.y) - up * Vector3(dir.x, 0, -dir.y).dot(up)).normalized()
			spots.append(Transform3D(Basis(ahead.cross(up), up, -ahead), game.world.ground.spot(at) + up * 0.035))
		side = -side
		gone += PACE
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = _sole()
	many.instance_count = spots.size()
	for i in spots.size():
		many.set_instance_transform(i, spots[i])
	_steps = MultiMeshInstance3D.new()
	_steps.multimesh = many
	_steps.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	game.world.add_child(_steps)


func _normal(at: Vector2) -> Vector3:
	var tilt := game.world.ground.slope(at)
	return Vector3(-tilt.x, 1.0, tilt.y).normalized()


## The print of a boot: darker in the middle, soft at its edge.
static func _sole() -> Mesh:
	var card := PlaneMesh.new()
	card.size = Vector2(0.30, 0.52)
	var paint := StandardMaterial3D.new()
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	paint.albedo_color = Color(0.17, 0.10, 0.05, 0.82)
	paint.render_priority = 1
	var soft := GradientTexture2D.new()
	soft.width = 32
	soft.height = 48
	var edge := Gradient.new()
	edge.set_color(0, Color.WHITE)
	edge.set_color(1, Color(1, 1, 1, 0))
	edge.add_point(0.62, Color(1, 1, 1, 0.92))
	soft.gradient = edge
	soft.fill = GradientTexture2D.FILL_RADIAL
	soft.fill_from = Vector2(0.5, 0.5)
	soft.fill_to = Vector2(0.5, 0.02)
	paint.albedo_texture = soft
	card.material = paint
	return card


func tick(delta: float) -> void:
	_left -= delta
	_said -= delta
	_face.queue_redraw()
	var here := game.world.rider.place
	_child.step(delta, game.world.rig.camera.position.distance_to(_child.position))
	if here.distance_to(_line[-1]) < FOUND:
		Sound.play("tovush/qongiroq_kichik_1", 0.9)
		end(GOOD)
	elif _left <= 0.0:
		end(BAD)
	elif _said <= 0.0 and Land.nearest(_line, here).far > LOST:
		_said = 7.0
		says(Loc.t("oyin.iz_yoqoldi"))
