extends Node3D
## The open world. Until the rider of task 2.3 the camera itself travels along
## the Sand road from Samarqand to Buxoro, at the speed of a horse.
## Hold the screen: 4 times faster. Drag: look around.

const DUST := Color(0.89, 0.78, 0.61)
const PACE := 10.0 # metres per second
const EYE := 3.2 # metres above the ground

var ground := Ground.load_file()
var terrain := Terrain.new(ground)
var camera := Camera3D.new()
var way: PackedVector2Array
var gone := 0.0
var look := Vector2.ZERO
var held := false
var _eye := 0.0


func _ready() -> void:
	var map: Dictionary = Karvon.load_world().map
	way = Land.path(map, "qum_yoli", "samarqand")
	add_child(_sky())
	add_child(_sun())
	add_child(terrain)
	camera.far = Terrain.SIGHT
	camera.near = 0.2
	camera.fov = 62.0
	add_child(camera)
	_eye = ground.height(way[0]) + EYE
	_travel(0.0)


func _process(delta: float) -> void:
	_travel(delta)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventScreenTouch or event is InputEventMouseButton:
		held = event.pressed
	elif event is InputEventScreenDrag or (event is InputEventMouseMotion and held):
		look.x = wrapf(look.x - event.relative.x * 0.004, -PI, PI)
		look.y = clampf(look.y - event.relative.y * 0.003, -0.5, 0.5)


func _travel(delta: float) -> void:
	gone = fmod(gone + PACE * (4.0 if held else 1.0) * delta, Land.length(way))
	var pos := Land.point(way, gone)
	var ahead := Land.point(way, gone + 30.0) - pos
	terrain.follow(pos)
	var high := maxf(ground.height(pos), Ground.WATER) + EYE
	_eye = high if absf(high - _eye) > 5.0 else lerpf(_eye, high, 1.0 - exp(-4.0 * delta))
	camera.position = Vector3(pos.x, _eye, -pos.y)
	camera.rotation = Vector3(look.y - 0.03, ahead.angle() - PI / 2.0 + look.x, 0)


func _sky() -> WorldEnvironment:
	var paint := ProceduralSkyMaterial.new()
	paint.sky_top_color = Color(0.36, 0.56, 0.74)
	paint.sky_horizon_color = DUST
	paint.sky_curve = 0.12
	paint.ground_horizon_color = DUST
	paint.ground_bottom_color = DUST
	paint.sun_angle_max = 12.0
	var sky := Sky.new()
	sky.sky_material = paint
	sky.radiance_size = Sky.RADIANCE_SIZE_32
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.74, 0.76, 0.90)
	env.ambient_light_energy = 0.40
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_DEPTH
	env.fog_light_color = DUST
	env.fog_depth_begin = 40.0
	env.fog_depth_end = Terrain.SIGHT - 20.0
	env.fog_depth_curve = 1.0
	env.fog_sky_affect = 0.0
	var node := WorldEnvironment.new()
	node.environment = env
	return node


## No shadow map: on phones it draws the whole scene three times.
func _sun() -> DirectionalLight3D:
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-24, 38, 0)
	sun.light_color = Color(1.0, 0.90, 0.74)
	sun.light_energy = 1.25
	return sun
