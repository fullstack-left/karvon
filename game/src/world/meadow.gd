class_name Meadow
extends MultiMeshInstance3D
## Grass and flowers in front of the eye, all in one draw call. The processor
## only slides the patch; grass.gdshader decides what grows where.

## [how far it reaches, metres between tufts, crossed pictures in a tuft, bends]
const SPEND := [[25.0, 0.90, 2, 1], [38.0, 0.72, 2, 1], [62.0, 0.66, 3, 2]]

var reach: float
var gap: float


func _init(paint: ShaderMaterial) -> void:
	var spend: Array = SPEND[Quality.level]
	reach = spend[0]
	gap = spend[1]
	paint.set_shader_parameter("picture", load("res://assets/tabiat/barg.png"))
	paint.set_shader_parameter("reach", reach)
	paint.set_shader_parameter("gap", gap)
	var side := int(ceil(reach / gap))
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.mesh = _tuft(spend[2], spend[3], paint)
	var spots := PackedVector3Array()
	for z in range(-side, side + 1):
		for x in range(-side, side + 1):
			if x * x + z * z <= side * side:
				spots.append(Vector3(x, 0, z) * gap)
	multimesh.instance_count = spots.size()
	for i in spots.size():
		multimesh.set_instance_transform(i, Transform3D(Basis.IDENTITY, spots[i]))
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	custom_aabb = AABB(Vector3(-reach, -8, -reach), Vector3(reach * 2, 34, reach * 2))


## `eye` on the ground plane (x, z) and where it looks: the patch lies ahead of it.
func follow(eye: Vector2, ahead: Vector2) -> void:
	var middle := eye + ahead * reach * 0.66
	var snap := (middle / gap).round() * gap
	position = Vector3(snap.x, 0, snap.y)
	multimesh.mesh.surface_get_material(0).set_shader_parameter("middle", middle)


## Crossed pictures, one metre high and wide. The corners are shared: with some
## thousand tufts every corner less is a lot of work less.
static func _tuft(cards: int, bends: int, paint: Material) -> ArrayMesh:
	var points := PackedVector3Array()
	var uvs := PackedVector2Array()
	var order := PackedInt32Array()
	for i in cards:
		var side := Vector3(cos(i * PI / cards), 0, sin(i * PI / cards)) * 0.5
		var lean := side.cross(Vector3.UP) * 0.24
		for j in bends + 1:
			var high := float(j) / bends
			var middle := Vector3.UP * high + lean * high * high
			var n := points.size()
			points.append_array(PackedVector3Array([-side + middle, side + middle]))
			uvs.append_array(PackedVector2Array([Vector2(0, 1 - high), Vector2(1, 1 - high)]))
			if j < bends:
				order.append_array([n, n + 1, n + 3, n, n + 3, n + 2])
	var parts := []
	parts.resize(Mesh.ARRAY_MAX)
	parts[Mesh.ARRAY_VERTEX] = points
	parts[Mesh.ARRAY_TEX_UV] = uvs
	parts[Mesh.ARRAY_INDEX] = order
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, parts)
	mesh.surface_set_material(0, paint)
	return mesh
