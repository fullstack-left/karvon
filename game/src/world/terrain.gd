class_name Terrain
extends Node3D
## The ground around the caravan: 7 x 7 tiles of 128 metres that follow it.
## Nothing is created on the way. A tile left behind moves to the front, and
## the shader reads the heights of the new place. Tiles near the caravan have
## a finer mesh; beyond SIGHT everything is dust.

const TILE := 128.0
const REACH := 3 # tiles in every direction
const SIDE := REACH * 2 + 1
const SIGHT := 350.0 # docs/DUNYO.md
const NEAR := 1 # tiles with the fine mesh

var ground: Ground
var tiles: Array[MeshInstance3D] = []
var cells: Array[Vector2i] = []
var center := Vector2i(1 << 20, 0) # no real place, so the first follow() fills all
var water := MeshInstance3D.new()
var scatter: Scatter
var _fine: ArrayMesh
var _rough: ArrayMesh


func _init(land: Ground) -> void:
	ground = land
	scatter = Scatter.new(land)
	var noise := grain()
	var paint := ShaderMaterial.new()
	paint.shader = preload("res://src/world/ground.gdshader")
	paint.set_shader_parameter("heights", land.height_picture())
	paint.set_shader_parameter("marks", land.mark_picture())
	paint.set_shader_parameter("grain", noise)
	paint.set_shader_parameter("map_start", land.start)
	paint.set_shader_parameter("map_size", Vector2(land.wide, land.tall) * land.step)
	paint.set_shader_parameter("map_step", land.step)
	_fine = _mesh(32, paint)
	_rough = _mesh(16, paint)
	for i in SIDE * SIDE:
		var tile := MeshInstance3D.new()
		tile.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		tiles.append(tile)
		cells.append(Vector2i.ZERO)
		add_child(tile)
		scatter.add_tile(tile)
	var plane := PlaneMesh.new()
	plane.size = Vector2(SIGHT, SIGHT) * 2.0
	var blue := ShaderMaterial.new()
	blue.shader = preload("res://src/world/water.gdshader")
	blue.set_shader_parameter("grain", noise)
	plane.material = blue
	water.mesh = plane
	water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(water)


## Call every frame with the map position of the camera or the caravan.
func follow(pos: Vector2) -> void:
	water.position = Vector3(pos.x, Ground.WATER, -pos.y)
	var now := Vector2i((pos / TILE).floor())
	if now == center:
		return
	center = now
	for y in range(now.y - REACH, now.y + REACH + 1):
		for x in range(now.x - REACH, now.x + REACH + 1):
			var cell := Vector2i(x, y)
			var i := posmod(y, SIDE) * SIDE + posmod(x, SIDE)
			var far := maxi(absi(x - now.x), absi(y - now.y))
			var mesh := _fine if far <= NEAR else _rough
			if tiles[i].mesh != mesh:
				tiles[i].mesh = mesh
			if cells[i] != cell or tiles[i].position == Vector3.ZERO:
				cells[i] = cell
				tiles[i].position = Vector3((x + 0.5) * TILE, 0.0, -(y + 0.5) * TILE)
				scatter.fill(i, cell)


## A flat square of `n` x `n` cells with a skirt that hides the gap between
## a fine tile and a rough one.
func _mesh(n: int, paint: Material) -> ArrayMesh:
	var points := PackedVector3Array()
	var order := PackedInt32Array()
	var cell := TILE / n
	for y in range(-1, n + 2):
		for x in range(-1, n + 2):
			var edge := x < 0 or y < 0 or x > n or y > n
			points.append(Vector3(clampi(x, 0, n) * cell - TILE / 2.0, -4.0 if edge else 0.0,
					clampi(y, 0, n) * cell - TILE / 2.0))
	var row := n + 3
	for y in n + 2:
		for x in n + 2:
			var a := y * row + x
			order.append_array([a, a + 1, a + row, a + 1, a + row + 1, a + row])
	var parts := []
	parts.resize(Mesh.ARRAY_MAX)
	parts[Mesh.ARRAY_VERTEX] = points
	parts[Mesh.ARRAY_INDEX] = order
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, parts)
	mesh.surface_set_material(0, paint)
	# The shader lifts the points, so the engine must be told how high
	mesh.custom_aabb = AABB(Vector3(-TILE / 2.0, -8.0, -TILE / 2.0), Vector3(TILE, 34.0, TILE))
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
