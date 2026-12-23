class_name Fire
extends Node3D
## A camp fire: stones, logs, flames and the light they throw. Two draw calls.

const REACH := 9.0

var light := OmniLight3D.new()
var _time := 0.0


func _init() -> void:
	var wood := MeshInstance3D.new()
	wood.mesh = _heap()
	wood.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(wood)
	var flames := MeshInstance3D.new()
	var card := QuadMesh.new()
	card.size = Vector2(1.25, 1.5)
	card.center_offset = Vector3(0, 0.72, 0)
	var paint := ShaderMaterial.new()
	paint.shader = preload("res://src/world/fire.gdshader")
	card.material = paint
	flames.mesh = card
	flames.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(flames)
	light.light_color = Color("#ff9648")
	light.omni_range = REACH
	light.omni_attenuation = 1.1
	light.position.y = 0.9
	add_child(light)


func _process(delta: float) -> void:
	_time += delta
	light.light_energy = 3.2 + 0.45 * sin(_time * 9.0) * sin(_time * 5.3) + 0.25 * sin(_time * 21.0)


static func _heap() -> Mesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var log_mesh := CylinderMesh.new()
	log_mesh.top_radius = 0.045
	log_mesh.bottom_radius = 0.065
	log_mesh.height = 0.85
	log_mesh.radial_segments = 7
	log_mesh.rings = 1
	for i in 6: # leaning on each other
		var way := TAU * i / 6.0 + 0.3 * sin(i * 5.0)
		var at := Transform3D(Basis(Vector3.UP, way) * Basis(Vector3.RIGHT, 0.95), Vector3(0, 0.2, 0))
		_stamp(tool, log_mesh, at.translated_local(Vector3(0, -0.22, 0)), Color("#4a3022").lightened(0.06 * (i % 3)))
	var stone := SphereMesh.new()
	stone.radius = 0.13
	stone.height = 0.2
	stone.radial_segments = 7
	stone.rings = 4
	for i in 11:
		var way := TAU * i / 11.0
		var big := 0.8 + 0.35 * absf(sin(i * 7.3))
		var place := Vector3(cos(way), 0.05, sin(way)) * Vector3(0.62, 1, 0.62)
		_stamp(tool, stone, Transform3D(Basis(Vector3.UP, i * 1.7).scaled(Vector3(big, big, big * 0.8)), place), Color("#7d6f60").darkened(0.12 * (i % 3)))
	var paint := StandardMaterial3D.new()
	paint.vertex_color_use_as_albedo = true
	paint.vertex_color_is_srgb = true
	paint.roughness = 1.0
	tool.set_material(paint)
	return tool.commit()


static func _stamp(tool: SurfaceTool, mesh: PrimitiveMesh, at: Transform3D, tint: Color) -> void:
	var parts := mesh.get_mesh_arrays()
	var points: PackedVector3Array = parts[Mesh.ARRAY_VERTEX]
	var normals: PackedVector3Array = parts[Mesh.ARRAY_NORMAL]
	for i: int in parts[Mesh.ARRAY_INDEX]:
		tool.set_color(tint)
		tool.set_normal((at.basis * normals[i]).normalized())
		tool.add_vertex(at * points[i])
