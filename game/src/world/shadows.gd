class_name Shadows
extends MultiMeshInstance3D
## Soft patches of shade under everything that walks, all in one draw call.
## They stretch away from a low sun, which is all a phone can afford.

const MOST := 48

var ground: Ground
var _used := 0


func _init(land: Ground) -> void:
	ground = land
	var quad := PlaneMesh.new()
	quad.size = Vector2.ONE * 2.0
	var paint := ShaderMaterial.new()
	paint.shader = preload("res://src/world/shade.gdshader")
	paint.render_priority = -1
	quad.material = paint
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.mesh = quad
	multimesh.instance_count = MOST
	multimesh.visible_instance_count = 0
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	custom_aabb = AABB(Vector3(-5000, -100, -5000), Vector3(10000, 300, 10000))


func begin() -> void:
	_used = 0


## `size` is half the length and half the width of the body, `tall` its height.
func add(place: Vector2, way: float, size: Vector2, tall: float, sun: Vector3) -> void:
	if _used >= MOST:
		return
	var throw := Vector2(-sun.x, sun.z) * minf(tall / maxf(sun.y, 0.16), 2.6) * 0.42 if sun.y > 0.02 else Vector2.ZERO
	var middle := place + throw
	var slope := ground.slope(middle)
	var up := Vector3(-slope.x, 1.0, slope.y).normalized()
	var front := Vector3(cos(way), 0, -sin(way))
	var side := front.cross(up).normalized()
	front = up.cross(side).normalized()
	var stretch := throw.length()
	var along := absf(throw.normalized().dot(Vector2.from_angle(way))) if stretch > 0.01 else 0.0
	var body := Basis(side * (size.y + stretch * (1.0 - along) * 0.8), up, -front * (size.x + stretch * along * 0.8))
	multimesh.set_instance_transform(_used, Transform3D(body, ground.spot(middle) + up * 0.09))
	_used += 1


func finish(power: float) -> void:
	multimesh.visible_instance_count = _used
	multimesh.mesh.material.set_shader_parameter("power", power)
