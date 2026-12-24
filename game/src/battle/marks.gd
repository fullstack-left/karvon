class_name Marks
extends Node3D
## What a blow leaves in the air for a moment: the arc of the blade, dust where
## somebody was hit or fell, a line behind an arrow. A few pieces that are used
## again and again, one draw call each.

const ARC := 0.16 # seconds
const DUST := 0.55

var ring: MeshInstance3D # under the leader, so that he is not lost in the crowd
var _arcs: Array[MeshInstance3D] = []
var _dust: Array[MeshInstance3D] = []
var _age := {} # piece -> [age, whole, size]
var _next := [0, 0]


func _init() -> void:
	var soft := GradientTexture2D.new()
	soft.width = 32
	soft.height = 32
	soft.fill = GradientTexture2D.FILL_RADIAL
	soft.fill_from = Vector2(0.5, 0.5)
	soft.fill_to = Vector2(0.5, 0.0)
	soft.gradient = Gradient.new()
	soft.gradient.colors = [Color.WHITE, Color(1, 1, 1, 0)]
	var blade := _arc_mesh()
	var puff := QuadMesh.new()
	puff.size = Vector2(1.5, 1.1)
	var circle := TorusMesh.new()
	circle.inner_radius = 0.56
	circle.outer_radius = 0.66
	circle.rings = 28
	circle.ring_segments = 3
	ring = _piece(circle, _stuff(null, Color(1.0, 0.82, 0.3, 0.75), false))
	ring.scale.y = 0.15
	for i in 5:
		_arcs.append(_piece(blade, _stuff(null, Color("#fff4dc"), false)))
	for i in 7:
		_dust.append(_piece(puff, _stuff(soft, Color("#d8c19a"), true)))


func _piece(mesh: Mesh, stuff: Material) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = mesh
	m.material_override = stuff
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.visible = false
	add_child(m)
	return m


## `way` as everywhere: an angle on the map. A heavy one comes from above.
func arc(at: Vector3, way: float, heavy: bool, mirror: bool) -> void:
	var m := _arcs[_next[0]]
	_next[0] = (_next[0] + 1) % _arcs.size()
	m.position = at + Vector3.UP * 1.15
	m.rotation = Vector3(0, way - PI / 2.0, 0)
	m.rotate_object_local(Vector3.BACK, (1.15 if heavy else 0.32) * (-1.0 if mirror else 1.0))
	m.scale = Vector3.ONE * (1.25 if heavy else 1.0)
	_age[m] = [0.0, ARC, m.scale.x]
	m.visible = true


func dust(at: Vector3, big: float) -> void:
	var m := _dust[_next[1]]
	_next[1] = (_next[1] + 1) % _dust.size()
	m.position = at
	m.scale = Vector3.ONE * big
	_age[m] = [0.0, DUST, big]
	m.visible = true


func step(delta: float) -> void:
	for m: MeshInstance3D in _age.keys():
		var a: Array = _age[m]
		a[0] += delta
		var t: float = a[0] / a[1]
		if t >= 1.0:
			m.visible = false
			_age.erase(m)
			continue
		(m.material_override as StandardMaterial3D).albedo_color.a = (1.0 - t) * (0.75 if a[1] == ARC else 0.55)
		if a[1] == DUST:
			m.scale = Vector3.ONE * a[2] * (0.5 + 1.1 * sqrt(t))
			m.position.y += delta * 0.5


static func _stuff(picture: Texture2D, tone: Color, billboard: bool) -> StandardMaterial3D:
	var s := StandardMaterial3D.new()
	s.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	s.cull_mode = BaseMaterial3D.CULL_DISABLED
	s.vertex_color_use_as_albedo = true
	s.albedo_color = tone
	s.albedo_texture = picture
	if billboard:
		s.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
		s.billboard_keep_scale = true
	return s


## A sickle before the man, thin at its end.
func _arc_mesh() -> Mesh:
	var t := SurfaceTool.new()
	t.begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for i in 15:
		var part := i / 14.0
		var a := lerpf(-1.25, 1.25, part)
		var way := Vector3(sin(a), 0, -cos(a))
		t.set_color(Color(1, 1, 1, part * part))
		t.add_vertex(way * 1.75)
		t.set_color(Color(1, 1, 1, 0.0))
		t.add_vertex(way * lerpf(1.7, 1.05, part))
	return t.commit()
