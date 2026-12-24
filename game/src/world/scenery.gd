class_name Scenery
extends Node3D
## What an event looks like: the dry well, the broken cart, the old man in the
## middle of the road. data/sahna.json says what stands where; `ahead` and
## `right` are metres from the first camel, 0 degrees looks back at it.
##
## A thing in a scene is one of: "odam" a person (with "klip", "boy" his size,
## "kim" one of the caravan, "qolida" what he holds, "ustida" what he rides),
## "hayvon" an animal, "bino" anything of assets/bino, "olov" a fire, "kozlar"
## eyes in the dark, "yulduz" a falling star.

const FILE := "res://data/sahna.json"

static var _book := {}

var world: World
var place := Vector2.ZERO
var way := 0.0
var people: Array[Person] = []
var animals: Array[Camel] = []
var near_fire := false
var _moving := {} # animal -> [direction, speed]
var _eyes: Array[MeshInstance3D] = []
var _time := 0.0


static func book() -> Dictionary:
	if _book.is_empty():
		_book = JSON.parse_string(FileAccess.get_file_as_string(FILE))
	return _book


func _init(land: World, from: Vector2, heading: float) -> void:
	world = land
	place = from
	way = heading


func fill(spec: Dictionary) -> void:
	for t: Dictionary in spec.get("bor", []):
		if t.has("odam"):
			_person(t)
		elif t.has("hayvon"):
			_animal(t)
		elif t.has("bino"):
			_thing(t)
		elif t.has("olov"):
			var f := Fire.new()
			f.position = _spot(t.olov)
			add_child(f)
			near_fire = near_fire or t.olov[0] < 12.0
		elif t.has("kozlar"):
			_eyes_at(t.kozlar)
		elif t.has("yulduz"):
			_falling_star()


## The faces of the caravan that take part, so that they are not seen twice.
func ours() -> Array:
	return people.map(func(p: Person) -> String: return p.who).filter(func(w: String) -> bool: return w != "")


func step(delta: float, eye: Vector3) -> void:
	_time += delta
	for a in animals:
		var speed := 0.0
		if _moving.has(a):
			speed = _moving[a][1]
			var to: Vector2 = Vector2(a.position.x, -a.position.z) + _moving[a][0] * speed * delta
			a.position = world.ground.spot(to)
		a.step(delta, speed, eye.distance_to(a.global_position))
	for p in people:
		if p.get_parent() != self:
			p.ride(_moving.get(p.get_meta("on"), [0, 0.0])[1])
		p.step(delta, eye.distance_to(p.global_position))
	for i in _eyes.size(): # they shut now and then, never all at once
		_eyes[i].visible = fmod(_time + (i / 2) * 1.7, 5.3) > 0.25


func at(ahead: float, right: float) -> Vector2:
	return place + Vector2.from_angle(way) * ahead + Vector2.from_angle(way - PI / 2.0) * right


func _spot(from: Array) -> Vector3:
	return world.ground.spot(at(from[0], from[1])) + Vector3.UP * (from[2] if from.size() > 2 else 0.0)


## 0 degrees looks back at the caravan, 90 to the left hand of who comes.
func _turn(t: Dictionary) -> float:
	return way + PI + deg_to_rad(t.get("burchak", 0.0)) - PI / 2.0


func _person(t: Dictionary) -> void:
	var p := Person.new(t.odam, t.get("klip", "turish"))
	p.who = t.get("kim", "")
	p.position = _spot(t.joy)
	p.rotation.y = _turn(t)
	p.scale = Vector3.ONE * float(t.get("boy", 1.0))
	p.talking = t.get("gapiradi", false)
	p.mood = int(t.get("kayfiyat", 1))
	add_child(p)
	if t.has("qolida"):
		var hand := BoneAttachment3D.new()
		hand.bone_name = "RightHandItem"
		p.skeleton.add_child(hand)
		hand.add_child(_model(t.qolida))
	people.append(p)


func _animal(t: Dictionary) -> void:
	var a := Camel.new(t.hayvon, false, t.get("arava", false))
	a.position = _spot(t.joy)
	a.rotation.y = _turn(t)
	a.resting = t.get("yotadi", false)
	add_child(a)
	a.carry(t.get("yuk", false))
	if t.get("yovvoyi", false):
		a.strip()
	if a.resting:
		a.step(0.0, 0.0, 10.0)
		a.player.play("yotish")
		a._clip = "yotish"
	if t.has("yuradi"):
		_moving[a] = [Vector2.from_angle(a.rotation.y + PI / 2.0), float(t.yuradi)]
	animals.append(a)
	if t.has("ustida"):
		var p := Person.new(t.ustida)
		p.mount(a)
		p.set_meta("on", a)
		people.append(p)


func _thing(t: Dictionary) -> void:
	var m := _model(t.bino)
	m.position = _spot(t.joy)
	m.rotation = Vector3(deg_to_rad(t.get("yonga", 0.0)), _turn(t), deg_to_rad(t.get("qiya", 0.0)))
	m.scale = Vector3.ONE * float(t.get("boy", 1.0))
	add_child(m)


static func _model(name: String) -> Node3D:
	var m: Node3D = Camel.scene("res://assets/bino/%s.glb" % name).instantiate()
	for piece: MeshInstance3D in m.find_children("*", "MeshInstance3D", true, false):
		piece.cast_shadow = Quality.cast()
		for i in piece.mesh.get_surface_count():
			piece.set_surface_override_material(i, load("res://assets/bino/%s.tres" % piece.mesh.surface_get_material(i).resource_name))
	return m


## Pairs of green sparks beyond the light of the fire.
func _eyes_at(list: Array) -> void:
	var glow := StandardMaterial3D.new()
	glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	glow.albedo_color = Color("#d8ff9a")
	glow.disable_fog = true
	var ball := SphereMesh.new()
	ball.radius = 0.04
	ball.height = 0.075
	ball.radial_segments = 8
	ball.rings = 4
	ball.material = glow
	for spot: Array in list:
		for side: float in [-0.075, 0.075]:
			var e := MeshInstance3D.new()
			e.mesh = ball
			e.position = _spot([spot[0], spot[1] + side, 0.62])
			e.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(e)
			_eyes.append(e)


## It runs down the sky in a second and a half, again and again.
func _falling_star() -> void:
	var streak := MeshInstance3D.new()
	var card := QuadMesh.new()
	card.size = Vector2(74.0, 2.6)
	var paint := StandardMaterial3D.new()
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	paint.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	paint.cull_mode = BaseMaterial3D.CULL_DISABLED
	paint.disable_fog = true
	var fade := Gradient.new()
	fade.set_color(0, Color(0.7, 0.85, 1.0, 0.0))
	fade.set_color(1, Color(1.0, 1.0, 1.0, 1.0))
	var tail := GradientTexture1D.new()
	tail.gradient = fade
	paint.albedo_texture = tail
	card.material = paint
	streak.mesh = card
	streak.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(streak)
	var from := _spot([150.0, -110.0, 150.0])
	var to := _spot([170.0, 40.0, 78.0])
	streak.look_at_from_position(from, from + (from - _spot([0.0, 0.0])))
	var along := streak.global_basis.inverse() * (to - from)
	streak.rotate_object_local(Vector3.BACK, atan2(along.y, along.x))
	var run := create_tween().set_loops()
	run.tween_property(streak, "position", to, 1.5).from(from).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	run.parallel().tween_property(paint, "albedo_color:a", 0.0, 0.5).from(1.0).set_delay(1.0)
	run.tween_interval(2.6)
	run.tween_callback(func() -> void: paint.albedo_color.a = 1.0)


## Riders where the land ends, coming nearer in their own dust.
func riders(count: int) -> void:
	for i in mini(count, 7):
		var a := Camel.new(["ot_qora", "ot_jiyron", "ot_qora"][i % 3])
		a.position = _spot([56.0 + 4.6 * ((i * 2) % 3), (i - (mini(count, 7) - 1) / 2.0) * 2.7 + 0.7 * sin(i * 2.3) - 3.0])
		a.rotation.y = way + PI - PI / 2.0
		add_child(a)
		animals.append(a)
		_moving[a] = [Vector2.from_angle(way + PI), 2.3]
		var p := Person.new(["qaroqchi", "qaroqchi_2"][i % 2])
		p.mount(a)
		p.set_meta("on", a)
		people.append(p)
		if i % 2 == 0 or count < 4:
			var d := dust(4.2, 18)
			d.position = Vector3(0, 0.7, 3.2)
			a.add_child(d)


## Dust that hangs behind hoofs.
static func dust(size: float, count: int) -> CPUParticles3D:
	var d := CPUParticles3D.new()
	d.amount = count
	d.lifetime = 2.6
	d.preprocess = 2.6
	d.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	d.emission_box_extents = Vector3(size * 1.6, 0.2, 0.6)
	d.direction = Vector3.UP
	d.spread = 40.0
	d.gravity = Vector3(0, 0.12, 0)
	d.initial_velocity_min = 0.3
	d.initial_velocity_max = 1.1
	d.scale_amount_min = size * 0.6
	d.scale_amount_max = size * 1.3
	var grow := Curve.new()
	grow.add_point(Vector2(0, 0.35))
	grow.add_point(Vector2(1, 1.0))
	d.scale_amount_curve = grow
	var fade := Gradient.new()
	fade.set_color(0, Color(0.70, 0.52, 0.33, 0.0))
	fade.set_color(1, Color(0.70, 0.52, 0.33, 0.0))
	fade.add_point(0.25, Color(0.70, 0.52, 0.33, 0.45))
	d.color_ramp = fade
	var card := QuadMesh.new()
	var paint := StandardMaterial3D.new()
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	paint.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	paint.billboard_keep_scale = true
	paint.vertex_color_use_as_albedo = true
	paint.disable_fog = true
	var soft := GradientTexture2D.new()
	var edge := Gradient.new()
	edge.set_color(0, Color.WHITE)
	edge.set_color(1, Color(1, 1, 1, 0))
	soft.gradient = edge
	soft.fill = GradientTexture2D.FILL_RADIAL
	soft.fill_from = Vector2(0.5, 0.5)
	soft.fill_to = Vector2(0.5, 0.0)
	paint.albedo_texture = soft
	card.material = paint
	d.mesh = card
	return d
