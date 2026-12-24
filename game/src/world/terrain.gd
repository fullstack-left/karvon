class_name Terrain
extends Node3D
## The land around the caravan. The ground is one mesh of rings, fine near the
## eye and coarse far away; it slides along in steps of its coarsest cell while
## the shader reads the heights of the new place. Nothing is created on the way
## and the whole ground is a single draw call. Beyond sight() everything is dust.

const SIGHT := 350.0 # docs/DUNYO.md, on a phone
const STEP := 16.0 # the coarsest cell, metres
## [cell, half of the side] of every ring, metres; one row for each Quality level
const RINGS := [
	[[2, 32], [4, 64], [8, 128], [16, 368]],
	[[2, 64], [4, 128], [8, 256], [16, 368]],
	[[2, 96], [4, 256], [8, 576]],
]

var ground: Ground
var land := MeshInstance3D.new()
var water := MeshInstance3D.new()
var scatter: Scatter # bushes and trees
var meadow: Meadow # grass around the eye
var stones: Stones
var _paints: Array[ShaderMaterial] = [] # all that read the baked maps
var _heights: ImageTexture
var _sun := Vector3.ZERO


func _init(here: Ground) -> void:
	ground = here
	var level: int = Quality.level
	# People, animals and walls first (0), then what they hide: the land, whose
	# colour is the dearest of all, the river and the sky under it, and last the
	# cut-out leaves. The picture is the same, but less is painted over.
	var paint := dress(load("res://src/world/ground_%d.gdshader" % level), 1)
	paint.set_shader_parameter("skin", load("res://assets/tabiat/yer_rang.webp"))
	if level > 0:
		paint.set_shader_parameter("relief", load("res://assets/tabiat/yer_relyef.png"))
	land.mesh = _rings(RINGS[level], paint)
	land.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(land)
	scatter = Scatter.new(here, dress(preload("res://src/world/card.gdshader"), 3), dress(preload("res://src/world/plant.gdshader"), 3))
	add_child(scatter)
	var grey := dress(preload("res://src/world/stone.gdshader"))
	grey.set_shader_parameter("skin", load("res://assets/tabiat/yer_rang.webp"))
	stones = Stones.new(scatter.flora, grey)
	add_child(stones)
	meadow = Meadow.new(dress(preload("res://src/world/grass.gdshader"), 3))
	add_child(meadow)
	var plane := PlaneMesh.new()
	plane.size = Vector2.ONE * sight() * 2.0
	var blue := ShaderMaterial.new()
	blue.shader = preload("res://src/world/water.gdshader")
	blue.render_priority = 2
	blue.set_shader_parameter("grain", grain())
	plane.material = blue
	water.mesh = plane
	water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(water)


static func sight() -> float:
	return SIGHT * Quality.of("sight")


## A material that knows the baked maps (map.gdshaderinc). `turn`: when it is drawn.
func dress(shader: Shader, turn := 0) -> ShaderMaterial:
	var paint := ShaderMaterial.new()
	paint.shader = shader
	paint.render_priority = turn
	if _heights == null:
		_heights = ground.height_picture()
	paint.set_shader_parameter("heights", _heights)
	paint.set_shader_parameter("shape", preload("res://assets/tabiat/yer_shakl.png"))
	paint.set_shader_parameter("kinds", preload("res://assets/tabiat/yer_tur.png"))
	paint.set_shader_parameter("grain", grain())
	paint.set_shader_parameter("map_start", ground.start)
	paint.set_shader_parameter("map_size", Vector2(ground.wide, ground.tall) * ground.step)
	paint.set_shader_parameter("map_step", ground.step)
	_paints.append(paint)
	return paint


## Where the light comes from: dunes and clouds shade the land by it.
func shine(sun: Vector3) -> void:
	if sun == _sun:
		return
	_sun = sun
	scatter.shine(sun)
	for paint in _paints:
		paint.set_shader_parameter("sun", sun)


## Call every frame with the map position of the camera or the caravan.
func follow(pos: Vector2) -> void:
	var eye := Vector2(pos.x, -pos.y)
	water.position = Vector3(eye.x, Ground.WATER, eye.y)
	var snap := (eye / STEP).round() * STEP
	land.position = Vector3(snap.x, 0.0, snap.y)
	land.mesh.surface_get_material(0).set_shader_parameter("eye", eye)
	scatter.follow(pos)
	stones.follow(pos)
	var camera := get_viewport().get_camera_3d() if is_inside_tree() else null
	if camera != null:
		var ahead := -camera.global_basis.z
		meadow.follow(Vector2(camera.global_position.x, camera.global_position.z), Vector2(ahead.x, ahead.z).normalized())
	else:
		meadow.follow(eye, Vector2.ZERO)


## Flat squares inside each other, the near ones first so they hide the far.
## UV tells the shader the size of the cell and where the ring ends.
static func _rings(rings: Array, paint: Material) -> ArrayMesh:
	var points := PackedVector3Array()
	var uvs := PackedVector2Array()
	var order := PackedInt32Array()
	var hole := 0
	for ring: Array in rings:
		var cell: int = ring[0]
		var half: int = ring[1]
		var n := half * 2 / cell
		var first := points.size()
		for z in n + 1:
			for x in n + 1:
				points.append(Vector3(x * cell - half, 0, z * cell - half))
				uvs.append(Vector2(cell, half if ring != rings[-1] else 1 << 20))
		for z in n:
			for x in n:
				var a := Vector2i(x * cell - half, z * cell - half)
				if a.x >= -hole and a.x < hole and a.y >= -hole and a.y < hole:
					continue
				var i := first + z * (n + 1) + x
				order.append_array([i, i + 1, i + n + 2, i, i + n + 2, i + n + 1])
		hole = half
	var parts := []
	parts.resize(Mesh.ARRAY_MAX)
	parts[Mesh.ARRAY_VERTEX] = points
	parts[Mesh.ARRAY_TEX_UV] = uvs
	parts[Mesh.ARRAY_INDEX] = order
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, parts)
	mesh.surface_set_material(0, paint)
	# The shader lifts the points, so the engine must be told how high
	mesh.custom_aabb = AABB(Vector3(-hole, -8.0, -hole), Vector3(hole * 2, 34.0, hole * 2))
	return mesh


static var _grain: ImageTexture


## The small noise that sand, water and storm share.
static func grain() -> ImageTexture:
	if _grain == null:
		var noise := FastNoiseLite.new()
		noise.seed = 3
		noise.frequency = 0.025
		noise.fractal_octaves = 4
		var picture := noise.get_seamless_image(256, 256)
		picture.generate_mipmaps()
		_grain = ImageTexture.create_from_image(picture)
	return _grain
