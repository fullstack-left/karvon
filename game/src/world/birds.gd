class_name Birds
extends MultiMeshInstance3D
## A flock on the ground beside the road that flies up when the caravan comes
## near, and one high in the sky. Wings and way are moved by the shader, so
## the whole flock is one draw call and no work.

signal flew

const COUNT := 16
const START := 27.0 # metres: now they are afraid
const FLIGHT := 9.0 # seconds until they are out of sight
const REST := [30.0, 80.0]

var world: World
var _paint := ShaderMaterial.new()
var _at := Vector2.ZERO
var _time := -1.0 # since they flew up, below zero while they sit
var _left := 12.0
var _out := false


func _init(land: World) -> void:
	world = land
	_paint.shader = preload("res://src/world/birds.gdshader")
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_custom_data = true
	many.mesh = _bird()
	many.instance_count = COUNT
	multimesh = many
	material_override = _paint
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	custom_aabb = AABB(Vector3(-60, -5, -60), Vector3(120, 60, 120))
	visible = false


func step(delta: float, seen: bool) -> void:
	if delta <= 0.0:
		visible = _out and seen
		return
	visible = _out and seen
	if not _out:
		_left -= delta
		if _left <= 0.0 and world.clock.night() < 0.3 and world.rider.speed > 1.0:
			_sit()
		return
	if _time < 0.0:
		var far := world.rider.place.distance_to(_at)
		if far < START:
			_time = 0.0
			flew.emit()
		elif far > 130.0:
			_rest()
		return
	_time += delta
	_paint.set_shader_parameter("since", _time)
	if _time > FLIGHT:
		_rest()


## One picture of them at this place, see Warm; INF puts them away again.
func pose(spot: Vector3) -> void:
	_out = spot != Vector3.INF
	visible = _out
	if _out:
		position = spot


func _rest() -> void:
	_out = false
	visible = false
	_left = randf_range(REST[0], REST[1])


## Down on the ground ahead, a little beside the way.
func _sit() -> void:
	var way := world.rider.heading
	_at = world.rider.place + Vector2.from_angle(way) * randf_range(80.0, 95.0) + Vector2.from_angle(way + PI / 2.0) * randf_range(9.0, 16.0) * [-1.0, 1.0].pick_random()
	if world.ground.height(_at) < Ground.WATER + 0.3:
		_left = 5.0
		return
	position = world.ground.spot(_at)
	for i in COUNT:
		var spot := Vector2.from_angle(randf() * TAU) * sqrt(randf()) * 5.5
		var there := world.ground.spot(_at + spot) - position
		multimesh.set_instance_transform(i, Transform3D(Basis(Vector3.UP, randf() * TAU), there + Vector3.UP * 0.05))
		multimesh.set_instance_custom_data(i, Color(randf(), randf(), randf(), 1.0))
	# Away from the caravan and to the side
	var off := (_at - world.rider.place).normalized().rotated(randf_range(-0.7, 0.7))
	_paint.set_shader_parameter("away", Vector3(off.x, 0.55, -off.y).normalized())
	_paint.set_shader_parameter("since", -1.0)
	_time = -1.0
	_out = true


## Body, tail and two wings that lie in the x axis: 8 triangles. UV.x says how
## far out on a wing a corner is, UV.y how pale.
static func _bird() -> Mesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var dark := 0.0
	var pale := 1.0
	var put := func(points: Array, out: Array, tone: float) -> void:
		for i in 3:
			tool.set_uv(Vector2(out[i], tone))
			tool.set_normal(Vector3.UP)
			tool.add_vertex(points[i])
	var nose := Vector3(0, 0.03, -0.17)
	var back := Vector3(0, 0.05, 0.02)
	var tail := Vector3(0, 0.02, 0.20)
	for side: float in [-1.0, 1.0]:
		put.call([nose, Vector3(side * 0.045, 0.0, 0.0), back], [0, 0, 0], pale)
		put.call([back, Vector3(side * 0.045, 0.0, 0.0), tail], [0, 0, 0], dark)
		put.call([Vector3(side * 0.02, 0.04, -0.07), Vector3(side * 0.20, 0.04, -0.05), Vector3(side * 0.02, 0.04, 0.07)], [0, 0.5, 0], dark)
		put.call([Vector3(side * 0.20, 0.04, -0.05), Vector3(side * 0.36, 0.04, 0.05), Vector3(side * 0.02, 0.04, 0.07)], [0.5, 1, 0], dark)
	return tool.commit()
