extends Node3D
## The first 3D scene: sand, sun and dust, with a camera that turns slowly.
## It only proves that the build runs on a phone; task 2.2 replaces the ground.

const SAND := Color(0.72, 0.55, 0.37)
const DUST := Color(0.89, 0.78, 0.61)
const SIGHT := 350.0 # metres, docs/DUNYO.md
const TURN := 0.12 # radians per second

var camera := Camera3D.new()


func _ready() -> void:
	add_child(_sky())
	add_child(_sun())
	add_child(_ground())
	add_child(_stones())
	camera.far = SIGHT
	camera.fov = 60.0
	add_child(camera)
	_turn_to(0.0)


func _process(_delta: float) -> void:
	_turn_to(Time.get_ticks_msec() / 1000.0 * TURN)


func _turn_to(angle: float) -> void:
	var from := Vector3(sin(angle) * 14.0, 4.0, cos(angle) * 14.0)
	camera.look_at_from_position(from, Vector3(0, 1.5, 0))


func _sky() -> WorldEnvironment:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = DUST
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.80, 0.80, 0.92)
	env.ambient_light_energy = 0.32
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_DEPTH
	env.fog_light_color = DUST
	env.fog_depth_begin = 60.0
	env.fog_depth_end = SIGHT - 10.0
	env.fog_sky_affect = 0.0
	var node := WorldEnvironment.new()
	node.environment = env
	return node


func _sun() -> DirectionalLight3D:
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-38, 50, 0)
	sun.light_color = Color(1.0, 0.92, 0.80)
	sun.light_energy = 0.5
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 60.0
	return sun


func _ground() -> MeshInstance3D:
	var plane := PlaneMesh.new()
	plane.size = Vector2(SIGHT, SIGHT) * 2.0
	plane.material = _paint(SAND)
	var node := MeshInstance3D.new()
	node.mesh = plane
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return node


## Stones show that the camera moves and how far the dust lets you see.
func _stones() -> MultiMeshInstance3D:
	var stone := SphereMesh.new()
	stone.radial_segments = 7
	stone.rings = 3
	stone.material = _paint(Color(0.62, 0.45, 0.29))
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = stone
	many.instance_count = 200
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	for i in many.instance_count:
		var way := rng.randf() * TAU
		var far := 3.0 if i == 0 else rng.randf_range(18.0, SIGHT * 0.8)
		var size := rng.randf_range(0.5, 2.4)
		var form := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(size, size * 0.7, size))
		many.set_instance_transform(i, Transform3D(form, Vector3(cos(way) * far, 0.0, sin(way) * far)))
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	return node


func _paint(color: Color) -> StandardMaterial3D:
	var paint := StandardMaterial3D.new()
	paint.albedo_color = color
	paint.roughness = 1.0
	return paint
