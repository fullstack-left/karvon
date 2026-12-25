class_name ScoutPlay
extends Play
## Ahead on the horse, alone and at full gallop, to a hill from which the land
## can be seen. If somebody waits there, he sits by a small fire behind it:
## look from the top and turn round, or ride on and be seen.

const SECONDS := 42.0
const TOP := 9.0 # metres from the mark: he sees
const NOTICED := 27.0 # metres from their fire
const LOOKING := 2.6 # seconds he looks before he turns round

var hill := Vector2.ZERO
var den := Vector2.INF # where they sit, INF: nobody
var _left := SECONDS
var _seen := 0.0
var _horse: Camel
var _man: Person
var _gang: Array[Person] = []
var _things: Array[Node3D] = []
var _face := Control.new()


func _init(owner_game: Game) -> void:
	super(owner_game)
	skipped = BAD


func begin() -> void:
	var world := game.world
	world.stage.clear()
	world.unlook()
	world.caravan.visible = false
	world.caravan.lead.visible = false
	world.rider.gallop = true
	game.riding_play = true
	_horse = Camel.new("ot_jiyron")
	world.rider.model.add_child(_horse)
	_man = Person.new("karvonboshi")
	_man.mount(_horse)
	_find_hill()
	_flag()
	if int(game.k.trip.get("lurk", 0)) > 0:
		_sit(int(game.k.trip.lurk))
	Sound.play("tovush/tuya_ovoz_1", 0.3, 1.9)
	task(Loc.t("razvedka.top"))


func leave() -> void:
	game.world.caravan.visible = true
	game.world.caravan.lead.visible = true
	game.world.rider.gallop = false
	for thing: Node3D in _things:
		thing.queue_free()
	_horse.queue_free()


func dress() -> void:
	_face.set_anchors_preset(Control.PRESET_FULL_RECT)
	_face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_face.draw.connect(_draw_face)
	add_child(_face)


## The highest ground a good way ahead, where a horse can go.
func _find_hill() -> void:
	var world := game.world
	var from := world.rider.place
	var best := -INF
	hill = from + Vector2.from_angle(world.rider.heading) * 110.0
	for i in 60:
		var way := world.rider.heading + randf_range(-0.8, 0.8)
		var at := from + Vector2.from_angle(way) * randf_range(95.0, 140.0)
		var high := world.ground.height(at)
		if high > best and high > Ground.WATER + 1.0 and _free(from, at):
			best = high
			hill = at


func _free(from: Vector2, to: Vector2) -> bool:
	var world := game.world
	for i in 12:
		var p := from.lerp(to, i / 11.0)
		if world.ground.height(p) < Ground.WATER + 0.3 or world.rider._closed(p) != "" or world.places.solid(p):
			return false
	return true


func _flag() -> void:
	var pole := MeshInstance3D.new()
	var stick := CylinderMesh.new()
	stick.top_radius = 0.035
	stick.bottom_radius = 0.05
	stick.height = 3.4
	stick.radial_segments = 6
	stick.rings = 0
	pole.mesh = stick
	pole.material_override = _plain(Color("#6B4A2C"))
	pole.position = game.world.ground.spot(hill) + Vector3.UP * 1.7
	var cloth := MeshInstance3D.new()
	var piece := PrismMesh.new()
	piece.size = Vector3(1.1, 0.7, 0.03)
	cloth.mesh = piece
	cloth.rotation.z = -PI / 2.0
	cloth.position = Vector3(0.4, 1.25, 0)
	cloth.material_override = _plain(Kit.RED)
	pole.add_child(cloth)
	game.world.add_child(pole)
	_things.append(pole)


static func _plain(tone: Color) -> StandardMaterial3D:
	var paint := StandardMaterial3D.new()
	paint.albedo_color = tone
	paint.roughness = 1.0
	return paint


## By a small fire behind the hill: some sit, one stands watch.
func _sit(size: int) -> void:
	var world := game.world
	var way := (hill - world.rider.place).angle()
	for i in 30:
		den = hill + Vector2.from_angle(way + randf_range(-0.7, 0.7)) * randf_range(46.0, 58.0)
		if world.ground.height(den) > Ground.WATER + 0.6 and not world.places.solid(den) and world.ground.height(den) < world.ground.height(hill) + 1.0:
			break
	var seen := mini(size, 7)
	for i in seen:
		var a := TAU * i / seen
		var man := Person.new("qaroqchi" if i % 2 == 0 else "qaroqchi_2", "turish" if i == 0 else "otirish")
		man.position = world.ground.spot(den + Vector2.from_angle(a) * 1.9)
		man.rotation.y = a + PI / 2.0
		_put(man)
		_gang.append(man)
	for i in 2:
		var horse := Camel.new(["ot_qora", "ot_saman"][i])
		horse.position = world.ground.spot(den + Vector2(4.5, -1.5 + i * 2.4))
		horse.rotation.y = randf() * TAU
		_put(horse)
	var fire := MeshInstance3D.new()
	var glow := SphereMesh.new()
	glow.radius = 0.28
	glow.height = 0.7
	glow.radial_segments = 8
	glow.rings = 4
	fire.mesh = glow
	var hot := _plain(Color("#FF9A3C"))
	hot.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	fire.material_override = hot
	fire.position = world.ground.spot(den) + Vector3.UP * 0.2
	_put(fire)


func _put(thing: Node3D) -> void:
	game.world.add_child(thing)
	_things.append(thing)


func tick(delta: float) -> void:
	var world := game.world
	var place := world.rider.place
	var eye := world.rig.camera.global_position
	_horse.step(delta, world.rider.speed, 4.0)
	_man.ride(world.rider.speed)
	_man.step(delta, 4.0)
	for man in _gang:
		man.step(delta, man.global_position.distance_to(eye))
	_face.queue_redraw()
	if den != Vector2.INF and place.distance_to(den) < NOTICED:
		game.k.trip.noticed = true
		says(Loc.t("razvedka.sezishdi"), Color("#FF9A8A"))
		Sound.play("tovush/shox")
		end(BAD)
		return
	if _seen > 0.0:
		_seen += delta
		var goal := den if den != Vector2.INF else hill + (hill - place).normalized() * 60.0
		if world.rider.speed < 1.0: # his eyes go where they sit
			world.rider.heading = rotate_toward(world.rider.heading, (goal - place).angle(), delta * 1.6)
		if _seen > LOOKING:
			end(GOOD)
		return
	_left -= delta
	if place.distance_to(hill) < TOP:
		_seen = 0.01
		game.touch.release()
		says(Loc.t("razvedka.kordim", {"n": int(game.k.trip.lurk)}) if den != Vector2.INF else Loc.t("razvedka.hech_kim"), Kit.YELLOW)
	elif _left <= 0.0:
		says(Loc.t("razvedka.kech"), Color("#FF9A8A"))
		end(BAD)


## The time that is left, and where the hill is.
func _draw_face() -> void:
	burn(_face, Vector2(size.x / 2.0 - 220.0, 112.0), 440.0, _left / SECONDS)
	if _seen > 0.0:
		return
	var camera := game.world.rig.camera
	var top := game.world.ground.spot(hill) + Vector3.UP * 4.2
	var spot := camera.unproject_position(top) * size / Vector2(camera.get_viewport().get_visible_rect().size) if not camera.is_position_behind(top) else Vector2(-1, 0)
	var ahead := Rect2(Vector2(60, 170), size - Vector2(120, 330)).has_point(spot)
	if not ahead:
		var side := camera.global_basis.x.dot(top - camera.global_position)
		spot = Vector2(size.x - 110.0 if side > 0.0 else 110.0, size.y * 0.42)
	var tip := Vector2(0, 26) if ahead else Vector2(30 * signf(spot.x - size.x / 2.0), 0)
	var wing := tip.orthogonal() * 0.75
	_face.draw_colored_polygon(PackedVector2Array([spot + tip, spot + wing, spot - wing]), Kit.YELLOW)
	var text := Loc.t("razvedka.metr", {"n": roundi(game.world.rider.place.distance_to(hill))})
	_face.draw_string_outline(Kit.theme().default_font, spot + Vector2(-70, -18), text, HORIZONTAL_ALIGNMENT_CENTER, 140, 24, 8, Kit.DARK)
	_face.draw_string(Kit.theme().default_font, spot + Vector2(-70, -18), text, HORIZONTAL_ALIGNMENT_CENTER, 140, 24, Kit.LIGHT)
