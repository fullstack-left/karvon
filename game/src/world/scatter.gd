class_name Scatter
extends RefCounted
## Stones, saxaul and grass on the tiles of Terrain. The same tile always gets
## the same plants, so a landmark is still there on the way back.

const STONES := 12
const PLANTS := 40

## Column of assets/osimlik.png (drawn by scripts/osimlik.py) and size in metres.
const SAXAUL := [0.0, 2.6]
const THORN := [1.0, 1.1]
const GRASS := [2.0, 1.0]
const REED := [3.0, 2.2]

var ground: Ground
var stones: Array[MultiMesh] = []
var plants: Array[MultiMesh] = []
var _stone := _stone_mesh()
var _plant := _plant_mesh()


func _init(land: Ground) -> void:
	ground = land


func add_tile(tile: Node3D) -> void:
	stones.append(_many(tile, _stone, STONES, false))
	plants.append(_many(tile, _plant, PLANTS, true))


func empty(i: int) -> void:
	stones[i].visible_instance_count = 0
	plants[i].visible_instance_count = 0


func fill(i: int, cell: Vector2i) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(cell)
	var corner := Vector2(cell) * Terrain.TILE
	_place(stones[i], rng, corner, 0.35)
	_place(plants[i], rng, corner, 0.6)


## Puts as many as fit; one that would stand on the road or in water is left out.
func _place(many: MultiMesh, rng: RandomNumberGenerator, corner: Vector2, steep: float) -> void:
	var used := 0
	for i in many.instance_count:
		var pos := corner + Vector2(rng.randf(), rng.randf()) * Terrain.TILE
		var size := rng.randf_range(0.25, 1.1)
		var turn := rng.randf() * TAU
		var dice := rng.randf()
		var mark := ground.mark(pos)
		if mark.r > 0.04 or ground.height(pos) < Ground.WATER + 0.3 or ground.slope(pos).length() > steep:
			continue
		if many.use_custom_data:
			var kind := _kind(mark, dice)
			size = kind[1] * rng.randf_range(0.7, 1.25)
			many.set_instance_custom_data(used, Color(kind[0], rng.randf(), 0, 0))
		elif mark.b > 0.15:
			continue
		var at := Vector3(pos.x - corner.x - Terrain.TILE / 2.0, ground.height(pos) - 0.06,
				-(pos.y - corner.y - Terrain.TILE / 2.0))
		many.set_instance_transform(used, Transform3D(Basis(Vector3.UP, turn).scaled(Vector3.ONE * size), at))
		used += 1
	many.visible_instance_count = used


static func _kind(mark: Color, dice: float) -> Array:
	if mark.b > 0.05:
		return REED
	if mark.g > 0.4:
		return THORN if dice < 0.2 else GRASS
	if mark.g > 0.03: # Qarnob: dry steppe
		return SAXAUL if dice < 0.15 else (THORN if dice < 0.6 else GRASS)
	return SAXAUL if dice < 0.6 else THORN


func _many(tile: Node3D, mesh: Mesh, count: int, kinds: bool) -> MultiMesh:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_custom_data = kinds
	many.mesh = mesh
	many.instance_count = count
	many.visible_instance_count = 0
	many.custom_aabb = AABB(Vector3(-66, -5, -66), Vector3(132, 34, 132))
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	tile.add_child(node)
	return many


## Three crossed pictures, one metre high and wide.
static func _plant_mesh() -> Mesh:
	var points := PackedVector3Array()
	var uvs := PackedVector2Array()
	for i in 3:
		var side := Vector3(cos(i * PI / 3), 0, sin(i * PI / 3)) * 0.5
		var a := [-side, side, side + Vector3.UP, -side, side + Vector3.UP, -side + Vector3.UP]
		points.append_array(PackedVector3Array(a))
		uvs.append_array(PackedVector2Array([Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 1), Vector2(1, 0), Vector2(0, 0)]))
	var parts := []
	parts.resize(Mesh.ARRAY_MAX)
	parts[Mesh.ARRAY_VERTEX] = points
	parts[Mesh.ARRAY_TEX_UV] = uvs
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, parts)
	var paint := ShaderMaterial.new()
	paint.shader = preload("res://src/world/plant.gdshader")
	paint.set_shader_parameter("picture", preload("res://assets/osimlik.png"))
	mesh.surface_set_material(0, paint)
	return mesh


static func _stone_mesh() -> Mesh:
	var ball := SphereMesh.new()
	ball.radial_segments = 8
	ball.rings = 4
	var tool := SurfaceTool.new()
	var data := ball.get_mesh_arrays()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_smooth_group(-1)
	for i: int in data[Mesh.ARRAY_INDEX]:
		var p: Vector3 = data[Mesh.ARRAY_VERTEX][i]
		var bump := 1.0 + 0.22 * sin(p.x * 9.0 + p.z * 5.0) + 0.15 * sin(p.y * 13.0 + p.x * 4.0)
		tool.set_color(Color(0.45, 0.36, 0.28).lerp(Color(0.70, 0.58, 0.44), clampf(p.y * 1.4 + 0.4, 0.0, 1.0)))
		tool.add_vertex(Vector3(p.x * 1.5 * bump, p.y * 0.95 * bump + 0.1, p.z * 1.1 * bump))
	tool.generate_normals()
	var paint := StandardMaterial3D.new()
	paint.vertex_color_use_as_albedo = true
	paint.vertex_color_is_srgb = true
	paint.roughness = 1.0
	paint.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
	tool.set_material(paint)
	return tool.commit()
