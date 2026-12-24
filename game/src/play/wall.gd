class_name WallPlay
extends Play
## Raboti Malik by night: a long brick wall, a torch that lights an arm's
## length, and among the carvings of a hundred travellers the camel of the
## father, with the star over its head.

const LONG := 19.0 # metres of wall
const HIGH := 4.4
const AWAY := 4.6 # from the wall to the eyes
const LIGHT := 3.1
const TOUCH := 0.62 # metres from the middle of a carving
const HELP := 32.0 # seconds until Xolmat can bear it no longer
const SKY := 140.0 # the wall stands above the land, where nothing else is
const GOAL := 0 # cells of assets/bino/oyma.png
const NAMES := ["", "tuya", "soxta", "echki", "quyosh", "otliq", "qol", "daraxt"]

var _root := Node3D.new()
var _lamp := OmniLight3D.new()
var _torch: Node3D
var _spots: Array = [] # [cell, x, y]
var _aim := Vector2(-LONG / 2.0 + 2.0, 1.6) # where the light is held
var _eye := -LONG / 2.0 + 2.0
var _time := 0.0
var _helped := false
var _found := false
var _down := Vector2.INF
var _gone := 0.0
var _face := Control.new()


func begin() -> void:
	var world := game.world
	world.stage.clear()
	world.show_hour(104.0)
	world.add_child(_root)
	_root.position = world.ground.spot(world.rider.place) + Vector3.UP * SKY
	_root.add_child(bricks(LONG, HIGH))
	_carve()
	_lamp.light_color = Color("#ffb066")
	_lamp.omni_range = LIGHT
	_lamp.omni_attenuation = 0.8
	_root.add_child(_lamp)
	_torch = Scenery._model("mashala")
	var flame := Fire.new()
	flame.scale = Vector3.ONE * 0.24
	flame.position.y = 0.52
	flame.get_child(0).visible = false # no logs in the air
	flame.light.visible = false
	flame.set_process(false)
	_torch.add_child(flame)
	_torch.rotation = Vector3(0.35, 0, -0.25)
	_root.add_child(_torch)
	_place(0.0)
	task(Loc.t("oyin.devor"))


func leave() -> void:
	_root.queue_free()


func dress() -> void:
	_face.set_anchors_preset(Control.PRESET_FULL_RECT)
	_face.mouse_filter = Control.MOUSE_FILTER_STOP
	_face.gui_input.connect(_input_wall)
	add_child(_face)
	move_child(_face, 0)


func _input_wall(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		if e.pressed:
			_down = e.position
			_gone = 0.0
			hold(point(e.position))
		elif _gone < 22.0:
			press(point(e.position))
	elif e is InputEventMouseMotion and e.button_mask & MOUSE_BUTTON_MASK_LEFT:
		_gone += e.relative.length()
		hold(point(e.position))


## The point of the wall under the finger.
func point(spot: Vector2) -> Vector2:
	var cam := game.world.rig.camera
	var from := cam.project_ray_origin(spot) - _root.position
	var dir := cam.project_ray_normal(spot)
	if dir.z > -0.05:
		return _aim
	var hit := from - dir * (from.z / dir.z)
	return Vector2(hit.x, hit.y)


func hold(at: Vector2) -> void:
	_aim = Vector2(clampf(at.x, -LONG / 2.0 + 0.4, LONG / 2.0 - 0.4), clampf(at.y, 0.5, HIGH - 0.6))


func press(at: Vector2) -> void:
	if _found:
		return
	hold(at)
	for s: Array in _spots:
		if Vector2(s[1], s[2]).distance_to(at) < TOUCH:
			if s[0] == GOAL:
				_find()
			else:
				Sound.play("tovush/qalam", 0.6)
				says(Loc.t("oyin.devor_" + NAMES[s[0]]))
			return


func _find() -> void:
	_found = true
	Sound.play("tovush/qongiroq_katta_1", 0.9)
	says(Loc.t("oyin.devor_topildi"), Kit.YELLOW, 4.0)
	_lamp.omni_range = LIGHT * 1.5
	await game.get_tree().create_timer(0.05 if DisplayServer.get_name() == "headless" else 2.4).timeout
	end(GOOD)


## Where the wanted one is, for the hint and for the tests.
func goal() -> Vector2:
	return Vector2(_spots[0][1], _spots[0][2])


func tick(delta: float) -> void:
	_time += delta
	_place(delta)
	if _time > HELP and not _helped and not _found:
		_helped = true
		_time = HELP - 14.0
		says(Loc.t("oyin.devor_chap" if goal().x < _aim.x else "oyin.devor_ong"), Kit.LIGHT, 4.5)
	if absf(goal().x - _aim.x) < 2.0:
		_helped = false # next time he is needed again


## The eyes go along with the torch, a little behind.
func _place(delta: float) -> void:
	var edge := LONG / 2.0 - 3.6
	_eye = lerpf(_eye, clampf(_aim.x, -edge, edge), 1.0 - exp(-2.6 * delta))
	var shake := 0.05 * sin(_time * 9.0) + 0.03 * sin(_time * 23.0)
	_lamp.position = Vector3(_aim.x, _aim.y + 0.1, 1.05 + shake * 0.4)
	_lamp.light_energy = 2.3 + shake * 5.0
	_torch.position = Vector3(_aim.x + 0.66, _aim.y - 1.05, 0.95)
	game.world.look(_root.position + Vector3(_eye, 1.95, AWAY), Vector2(0.0, 0.0), 50.0)


## Rows of bricks from the picture all walls are made of; uneven at the top.
## With a strip of ground at its foot.
static func bricks(long: float, high: float) -> MeshInstance3D:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var tall := 1.6
	var wide := 0.5
	var n := int(long / wide) + 12
	for row in 3:
		for i in n:
			var x := -long / 2.0 - 3.0 + i * wide
			var y := row * tall - 0.4
			var corners := [Vector2(x, y), Vector2(x + wide, y), Vector2(x + wide, y + tall), Vector2(x, y + tall)]
			for c: int in [0, 2, 1, 0, 3, 2]:
				var p: Vector2 = corners[c]
				if row == 2:
					p.y = minf(p.y, high + 0.22 * sin(p.x * 1.7) + 0.16 * sin(p.x * 4.1))
				tool.set_normal(Vector3.BACK)
				tool.set_uv(Vector2(p.x / (4.0 * tall), lerpf(0.496, 0.379, (p.y - y) / tall)))
				tool.set_color(Color("#d8b487").darkened(0.10 + 0.08 * sin(p.x * 0.9 + p.y)))
				tool.add_vertex(Vector3(p.x, p.y, 0.0))
	# and the ground at its foot
	for c: Vector2 in [Vector2(-1, 0), Vector2(1, 1), Vector2(1, 0), Vector2(-1, 0), Vector2(-1, 1), Vector2(1, 1)]:
		tool.set_normal(Vector3.UP)
		tool.set_uv(Vector2(0.02, 0.45))
		tool.set_color(Color("#a98256"))
		tool.add_vertex(Vector3(c.x * (long / 2.0 + 3.0), 0.0, (1.0 - c.y) * 7.0))
	var m := MeshInstance3D.new()
	m.mesh = tool.commit()
	var paint: StandardMaterial3D = load("res://assets/bino/naqsh.tres").duplicate()
	paint.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.material_override = paint
	return m


## Eleven carvings at eleven places; the wanted one never close to the start.
func _carve() -> void:
	var places: Array = []
	for i in 11:
		places.append(Vector2(-LONG / 2.0 + 1.5 + i * (LONG - 3.0) / 10.0, randf_range(1.15, 2.95)))
	var goal_at: int = randi_range(5, 10)
	var others := [1, 2, 3, 4, 5, 6, 7, 1, 3, 5]
	others.shuffle()
	_spots = [[GOAL, places[goal_at].x, places[goal_at].y]]
	places.remove_at(goal_at)
	for i in places.size():
		_spots.append([others[i], places[i].x, places[i].y])
	var paint := StandardMaterial3D.new()
	paint.albedo_texture = load("res://assets/bino/oyma.png")
	paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	paint.roughness = 1.0
	paint.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
	for s: Array in _spots:
		var card := QuadMesh.new()
		card.size = Vector2.ONE * (1.25 if s[0] == GOAL else randf_range(0.95, 1.3))
		var m := MeshInstance3D.new()
		m.mesh = card
		var own: StandardMaterial3D = paint.duplicate()
		own.uv1_scale = Vector3(0.25, 0.5, 1)
		own.uv1_offset = Vector3((s[0] % 4) * 0.25, (s[0] / 4) * 0.5, 0)
		m.material_override = own
		m.position = Vector3(s[1], s[2], 0.012)
		m.rotation.z = randf_range(-0.12, 0.12)
		_root.add_child(m)
