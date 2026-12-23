class_name Storm
extends Node3D
## Flying sand: two drums of streaks around the camera. `strength` rises in a
## few seconds and falls again; Heaven brings the dust closer by it.

const RISE := 6.0 # seconds

var strength := 0.0
var left := 0.0
var drums: Array[MeshInstance3D] = []


func _init() -> void:
	for far: float in [5.0, 13.0]:
		var pipe := CylinderMesh.new()
		pipe.top_radius = far
		pipe.bottom_radius = far
		pipe.height = far * 2.4
		pipe.radial_segments = 24
		pipe.rings = 1
		pipe.cap_top = false
		pipe.cap_bottom = false
		var paint := ShaderMaterial.new()
		paint.shader = preload("res://src/world/storm.gdshader")
		paint.set_shader_parameter("grain", Terrain.grain())
		paint.set_shader_parameter("tile", Vector2(far * 0.55, far * 0.9))
		pipe.material = paint
		var drum := MeshInstance3D.new()
		drum.mesh = pipe
		drum.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		drums.append(drum)
		add_child(drum)
	visible = false


func blow(seconds: float) -> void:
	left = seconds


func step(delta: float, eye: Vector3, dust: Color) -> void:
	left = maxf(left - delta, 0.0)
	strength = move_toward(strength, 1.0 if left > 0.0 else 0.0, delta / RISE)
	visible = strength > 0.01
	if visible:
		position = eye
		for drum in drums:
			drum.mesh.material.set_shader_parameter("strength", strength)
			drum.mesh.material.set_shader_parameter("dust", dust.lightened(0.18))
