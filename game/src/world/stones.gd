class_name Stones
extends MultiMeshInstance3D
## Stones lying about: many on gravel and in the hills, few on sand. All in one
## draw call, always the same ones in the same place.

const GAP := 9.0 # metres between two at most
const REACH := [70.0, 100.0, 170.0]
const MOVE := 8.0

var flora: Flora
var _set := Vector2(1e9, 0)


func _init(what_grows: Flora, paint: ShaderMaterial) -> void:
	flora = what_grows
	var side := int(REACH[Quality.level] * 2.0 / GAP) + 2
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.mesh = _stone(paint)
	multimesh.instance_count = side * side / 3
	multimesh.visible_instance_count = 0
	cast_shadow = Quality.cast()
	custom_aabb = AABB(Vector3(-5000, -100, -5000), Vector3(10000, 300, 10000))


func follow(eye: Vector2) -> void:
	if eye.distance_to(_set) < MOVE:
		return
	_set = eye
	var reach: float = REACH[Quality.level]
	var low := Vector2i(((eye - Vector2.ONE * reach) / GAP).floor())
	var top := Vector2i(((eye + Vector2.ONE * reach) / GAP).ceil())
	var used := 0
	for y in range(low.y, top.y + 1):
		for x in range(low.x, top.x + 1):
			if used < multimesh.instance_count and flora.stone(x, y, GAP):
				# A few big ones, many small; half sunk and lying on any side
				var size := lerpf(0.20, 1.5, pow(flora.view, 3.5)) * flora.size
				var lies := Basis(Vector3.UP, flora.turn) * Basis(Vector3.RIGHT, (flora.tint - 0.5) * 0.7)
				multimesh.set_instance_transform(used, Transform3D(lies.scaled(Vector3(size, size * lerpf(0.55, 0.95, flora.tint), size)), flora.ground.spot(flora.pos) + Vector3.UP * size * 0.12))
				used += 1
	multimesh.visible_instance_count = used


## A ball that was broken: flat cuts on all sides, worn edges.
static func _stone(paint: Material) -> ArrayMesh:
	var ball := SphereMesh.new()
	ball.radial_segments = [10, 14, 24][Quality.level]
	ball.rings = [6, 8, 13][Quality.level]
	ball.radius = 1.0
	ball.height = 2.0
	var rng := RandomNumberGenerator.new()
	rng.seed = 12
	var cuts: Array[Plane] = []
	for i in 9:
		cuts.append(Plane(Vector3(rng.randfn(), rng.randfn() * 0.8, rng.randfn()).normalized(), rng.randf_range(0.42, 0.74)))
	var data := ball.get_mesh_arrays()
	var points: PackedVector3Array = data[Mesh.ARRAY_VERTEX]
	for i in points.size():
		var p := points[i]
		for cut in cuts:
			var over := cut.distance_to(p)
			if over > 0.0:
				p -= cut.normal * over * 0.97
		points[i] = p * Vector3(1.25, 0.85, 0.95)
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i: int in data[Mesh.ARRAY_INDEX]:
		tool.set_smooth_group(-1) # every cut keeps its own light
		tool.add_vertex(points[i])
	tool.generate_normals()
	tool.index()
	tool.set_material(paint)
	return tool.commit()
