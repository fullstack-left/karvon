extends Node3D
## The open world: ground, sky, sun, the rider and the camera behind.
## A new journey starts at the gate of Samarqand, on the Sand road.

const DUST := Color(0.89, 0.78, 0.61)

var map: Dictionary = Karvon.load_world().map
var ground := Ground.load_file()
var terrain := Terrain.new(ground)
var rider := Rider.new(ground, map.edge)
var rig := CameraRig.new(rider)
var touch := Touch.new(rider, rig)


func _ready() -> void:
	add_child(_sky())
	add_child(_sun())
	add_child(terrain)
	add_child(rider)
	add_child(rig)
	var glass := CanvasLayer.new()
	glass.add_child(touch)
	add_child(glass)
	var way := Land.path(map, "qum_yoli", "samarqand")
	rider.put(Land.point(way, 260.0), (Land.point(way, 300.0) - Land.point(way, 260.0)).angle())
	rider.model.add_child(_stand_in())
	rig.reset()
	terrain.follow(rider.place)


func _process(_delta: float) -> void:
	terrain.follow(rider.place)


## Shows where the rider is until the camel of task 2.4 arrives.
func _stand_in() -> Node3D:
	var node := Node3D.new()
	for part: Array in [[Vector3(0, 1.5, 0), Vector3(0.7, 0.8, 2.0)], [Vector3(0, 2.2, -1.3), Vector3(0.3, 0.9, 0.3)], [Vector3(0, 2.4, 0), Vector3(0.45, 1.1, 0.35)]]:
		var piece := MeshInstance3D.new()
		var box := BoxMesh.new()
		box.size = part[1]
		piece.mesh = box
		piece.position = part[0]
		node.add_child(piece)
	return node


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
