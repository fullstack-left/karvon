class_name Prologue
extends CanvasLayer
## The first two minutes (docs/SSENARIY.md, "Birinchi 2 daqiqa"): a night in
## 1446, forty camels, a star to ride by, riders behind, a storm, and Rustam
## who lets Oqbosh go. Nothing is explained and nothing can be lost: whoever
## does nothing is led by the hand. Texts: data/talk.json, "prologue".

const START := Vector2(-560, 330) # red sand, no road and no house in sight
const AWAY := 1.15 # radians the caravan is off the star at first
const NIGHT := [87.0, 109.0] # time of the clock, which almost stands still
const LINE := 19 # camels that are really there; the dark holds the others
const PATIENCE := 16.0 # seconds before the caravan finds the way without help
const CHASE := 11.0 # metres per second

var game: Game
var world: World
var skipped := false
var _dark := ColorRect.new()
var _title := Kit.label("", "Sarlavha", HORIZONTAL_ALIGNMENT_CENTER)
var _name := Kit.label("", "Nom", HORIZONTAL_ALIGNMENT_CENTER)
var _text := Kit.para("", "Nom", 900)
var _under := Kit.column([_name, _text], -4)
var _press: Button
var _skip: Button
var _star := Control.new() # the mark round the pole star
var _riders: Array[Camel] = []
var _time := 0.0
var _north := 0.0 # seconds ridden towards the star
var _pressed := false
var _man: Person # Rustam on his feet
var _chase := 0.0 # metres between them and Oqbosh


func _init(owner_game: Game) -> void:
	game = owner_game
	world = game.world
	layer = 2


func _ready() -> void:
	_dark.color = Color(0.03, 0.02, 0.05)
	_dark.set_anchors_preset(Control.PRESET_FULL_RECT)
	_dark.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_star.set_anchors_preset(Control.PRESET_FULL_RECT)
	_star.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_star.visible = false
	_star.draw.connect(_draw_star)
	_text.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	for l: Label in [_title, _name, _text]:
		l.add_theme_color_override("font_outline_color", Color(Kit.DARK, 0.9))
		l.add_theme_constant_override("outline_size", 10)
	Kit.small(_title, 58)
	Kit.small(_name, 24)
	Kit.small(_text, 30)
	_name.add_theme_color_override("font_color", Kit.YELLOW)
	_skip = Kit.small(Kit.button(Loc.t("muqaddima.otish"), "TugmaKul", func() -> void: skipped = true, "", 56), 22) as Button
	var all := Control.new()
	all.theme = Kit.theme()
	all.set_anchors_preset(Control.PRESET_FULL_RECT)
	all.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for node: Control in [_star, _dark, _title, _under, _skip]:
		all.add_child(node)
	add_child(all)
	_title.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_under.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_under.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_under.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_under.offset_bottom = -34
	_skip.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_skip.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_skip.position += Vector2(-18 - game.safe.y, 18)
	Kit.mute(_under)
	_title.mouse_filter = Control.MOUSE_FILTER_IGNORE


## From the first dark to the last one. The game waits for it.
func play() -> void:
	_set_out()
	for part: Callable in [_night, _towards_the_star, _riders_behind, _into_the_storm, _farewell]:
		await part.call()
		if skipped:
			break
	await _shade(1.0, 0.3 if skipped else 2.2)
	_clean()


## The land of the story comes out of the dark, and this layer goes.
func leave() -> void:
	await _shade(0.0, 1.4, true)
	queue_free()


# --- the parts ---------------------------------------------------------------

func _set_out() -> void:
	world.clock.day = 1
	world.clock.time = NIGHT[0]
	world.put(START, PI / 2.0 + AWAY)
	var line: Array = []
	for i in LINE:
		line.append([["oddiy", "toq", "oddiy"][i % 3], true])
	world.caravan.line_up(line)
	world.caravan.crew([["rustam", "rustam"], ["sarbon", "dehqon"], ["", "qoriqchi"], ["", "savdogar"], ["", "dehqon"]])
	world.rig.rest = -0.24 # low, so that the star is in the picture
	world.rig.pitch = -0.24
	world.rig.beside = 4.4 # the line of camels must not stand before the star
	world.rig.camera.fov = 68.0
	world.rider.gallop = false
	world.rider.top = Rider.WALK * 0.75
	game.touch.pilot = _straight_on
	game.touch.visible = true


func _night() -> void:
	_shade(0.0, 3.0)
	await _wait(1.2)
	_title.text = Loc.letters(_line(0).text)
	await _wait(3.6)
	_title.text = ""
	await _say(_line(1), 5.2)


func _towards_the_star() -> void:
	_say(_line(2), 0.0)
	_star.visible = true
	var began := _time
	while not skipped and _north < 3.2:
		await get_tree().process_frame
		if _time - began > PATIENCE:
			game.touch.pilot = _to_the_star
		_star.queue_redraw()
	_star.visible = false
	Sound.play("tovush/qongiroq_katta_1", 0.6)
	_hush()
	game.touch.pilot = _to_the_star
	await _wait(1.6)


func _riders_behind() -> void:
	Sound.play("tovush/shox", 1.0)
	await _wait(1.9)
	if skipped:
		return
	_call_riders()
	world.look(Vector3.ZERO, Vector2.ZERO, 34.0) # _process holds the picture on them
	_say(_line(3), 0.0)
	await _wait(4.2)
	world.rig.rest = CameraRig.PITCH
	world.rig.beside = CameraRig.ASIDE
	world.unlook()
	_hush()


func _into_the_storm() -> void:
	world.storm.blow(120.0)
	_say(_line(4), 0.0)
	_offer(Loc.t("muqaddima.tez"), "tez_oq")
	var began := _time
	while not skipped and not _pressed and _time - began < 9.0:
		await get_tree().process_frame
	_take_back()
	_hush()
	world.rider.top = 8.6
	Sound.any("tovush/tuya_ovoz", 4, 0.8)
	create_tween().tween_property(world.rig.camera, "fov", 76.0, 1.2)
	await _wait(9.0)


## The two of them in the flying sand.
func _farewell() -> void:
	await _shade(1.0, 0.8)
	if skipped:
		return
	_let_riders_go()
	game.touch.pilot = Callable()
	game.touch.visible = false
	game.touch.release()
	world.caravan.line_up([["toq", true], ["oddiy", true]])
	world.caravan.crew([])
	world.put(world.rider.place, PI / 2.0)
	world.riding = true
	var here := world.rider.place
	var rustam := Person.new("rustam", "tinglash")
	add_child(rustam)
	rustam.position = world.ground.spot(here + Vector2(1.45, 1.9))
	rustam.rotation.y = -PI / 2.0 - 0.75 # to the head of the camel
	var from := world.ground.spot(here + Vector2(3.6, 5.4)) + Vector3.UP * 1.75
	var to := world.ground.spot(here + Vector2(0.5, 1.5)) + Vector3.UP * 1.55 - from
	world.look(from, Vector2(atan2(to.y, Vector2(to.x, to.z).length()), atan2(-to.x, -to.z)), 40.0)
	_man = rustam
	var lamp := OmniLight3D.new() # as much of a torch as the storm lets through
	lamp.light_color = Color(1.0, 0.74, 0.46)
	lamp.omni_range = 9.0
	lamp.light_energy = 2.0
	rustam.add_child(lamp)
	lamp.global_position = from + Vector3.UP * 0.9
	_shade(0.0, 1.2)
	Sound.any("tovush/arqon", 2, 0.9)
	await _say(_line(0, "M.2"), 3.2)
	rustam.talking = true
	rustam.play("gaplashish")
	await _say(_line(1, "M.2"), 3.4, true)
	rustam.talking = false
	rustam.play("tinglash")
	_offer(Loc.t("muqaddima.qoyib"), "tuya_oq")
	while not skipped and not _pressed:
		await get_tree().process_frame
	_take_back()
	_hush()
	Sound.any("tovush/tuya_ovoz", 4, 0.9)
	world.caravan.line_up([])
	world.rider.top = 2.4
	game.touch.pilot = _straight_on
	await _wait(1.5)
	await _say(_line(2, "M.2"), 5.0)
	_shade(1.0, 2.0)
	await _wait(2.0)


func _clean() -> void:
	_skip.visible = false
	_let_riders_go()
	_star.visible = false
	_title.text = ""
	_hush()
	_take_back()
	if _man != null:
		_man.queue_free()
		_man = null
	world.storm.left = 0.0
	world.storm.strength = 0.0
	world.rig.rest = CameraRig.PITCH
	world.rig.beside = CameraRig.ASIDE
	world.rider.gallop = false # a caravan never runs
	world.rider.top = Rider.WALK
	world.riding = false
	world.unlook()
	game.touch.pilot = Callable()
	game.touch.release()


# --- small things ------------------------------------------------------------

func _process(delta: float) -> void:
	if world == null or not is_instance_valid(world) or game.intro != self:
		return
	_time += delta
	world.riding = true
	world.clock.time = minf(NIGHT[0] + _time * 0.2, NIGHT[1])
	var off := absf(angle_difference(world.rider.heading, PI / 2.0))
	_north = _north + delta if off < 0.24 and world.rider.speed > 0.8 else 0.0
	if _man != null:
		_man.step(delta, 4.0)
	if _riders.is_empty():
		return
	_chase = maxf(_chase - (CHASE - world.rider.speed) * delta, 34.0)
	var eye := world.rig.camera.position
	for i in _riders.size():
		var behind := world.rider.heading + PI + 0.42 # beside the line of camels, not in it
		var spot := world.rider.place + Vector2.from_angle(behind + (i - 2.5) * 0.05) * (_chase + 3.0 * (i % 3))
		var horse := _riders[i]
		horse.position = world.ground.spot(spot)
		horse.rotation.y = world.rider.heading - PI / 2.0
		horse.step(delta, CHASE * 0.9, eye.distance_to(horse.position))
		for man: Node in horse.seat().get_children():
			if man is Person:
				man.ride(CHASE)
				man.step(delta, eye.distance_to(horse.position))
	if world.still:
		var ahead := world.rider.heading
		var from := world.ground.spot(world.rider.place + Vector2.from_angle(ahead - 1.9) * 3.4) + Vector3.UP * 2.4
		var to := _riders[2].position + Vector3.UP * 2.0 - from
		world.look(from, Vector2(atan2(to.y, Vector2(to.x, to.z).length()), atan2(-to.x, -to.z)), 34.0)


## Riders with torches at the edge of the dark.
func _call_riders() -> void:
	_chase = 74.0
	var fire := StandardMaterial3D.new()
	fire.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	fire.disable_fog = true
	fire.albedo_color = Color(1.0, 0.66, 0.26)
	var flame := SphereMesh.new()
	flame.radius = 0.16
	flame.height = 0.5
	flame.radial_segments = 8
	flame.rings = 4
	flame.material = fire
	for i in 6:
		var horse := Camel.new(["ot_qora", "ot_jiyron"][i % 2])
		world.add_child(horse)
		var man := Person.new(["qaroqchi", "qaroqchi_2"][i % 2])
		man.mount(horse)
		var torch := MeshInstance3D.new()
		torch.mesh = flame
		torch.position = Vector3(0.45, 1.25, -0.25)
		horse.seat().add_child(torch)
		if i % 3 == 0:
			var glow := OmniLight3D.new()
			glow.light_color = Color(1.0, 0.6, 0.28)
			glow.omni_range = 9.0
			glow.light_energy = 2.2
			torch.add_child(glow)
		_riders.append(horse)


func _let_riders_go() -> void:
	for horse in _riders:
		horse.queue_free()
	_riders.clear()


func _line(i: int, part := "M.1") -> Dictionary:
	return game.talk.prologue[part][i]


## Words at the bottom of the picture; `seconds` 0 leaves them there.
func _say(line: Dictionary, seconds: float, stay := false) -> void:
	_name.text = game.talk.people[line.who].name
	_name.visible = line.who != ""
	_text.text = Loc.letters(line.text)
	_under.visible = true
	if seconds > 0.0:
		await _wait(seconds)
		if not stay:
			_hush()


func _hush() -> void:
	_under.visible = false


## The one button of this moment, lower right, where the thumb is.
func _offer(text: String, picture: String) -> void:
	_pressed = false
	_press = Kit.button(text, "TugmaSariq", func() -> void: _pressed = true, picture.replace("_oq", "_qora"), 104)
	_press.custom_minimum_size.x = 260
	get_child(0).add_child(_press)
	_press.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	_press.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_press.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_press.position += Vector2(-40 - game.safe.y, -120)
	var beat := _press.create_tween().set_loops()
	beat.tween_property(_press, "modulate", Color(1.25, 1.2, 1.1), 0.45)
	beat.tween_property(_press, "modulate", Color.WHITE, 0.45)


func _take_back() -> void:
	if _press != null:
		_press.queue_free()
		_press = null


func _straight_on() -> Vector2:
	return Vector2.from_angle(world.rider.heading) * 0.55


func _to_the_star() -> Vector2:
	return Vector2(0, 0.55)


func _wait(seconds: float) -> void:
	var till := _time + seconds
	while not skipped and _time < till:
		await get_tree().process_frame


func _shade(to: float, seconds: float, always := false) -> void:
	var from := _dark.color.a
	var gone := 0.0
	while gone < seconds:
		if skipped and not always:
			break
		await get_tree().process_frame
		gone += get_process_delta_time()
		_dark.color.a = lerpf(from, to, smoothstep(0.0, 1.0, gone / seconds))
	_dark.color.a = to


## Temirqoziq stands still while all the others turn: a ring and its name.
func _draw_star() -> void:
	var camera := world.rig.camera
	var pole := Vector3(0, sin(Clock.LATITUDE), -cos(Clock.LATITUDE))
	var at := camera.position + pole * 300.0
	var size := _star.size
	var spot := camera.unproject_position(at) * size / Vector2(camera.get_viewport().get_visible_rect().size)
	var seen := not camera.is_position_behind(at) and Rect2(Vector2.ZERO, size).grow(-60).has_point(spot)
	if not seen: # an arrow at the side the star is on
		var side := signf(angle_difference(world.rig.yaw, PI / 2.0))
		var edge := Vector2(size.x / 2.0 - side * (size.x / 2.0 - 90.0), size.y * 0.32)
		var push := Vector2(-side * (10.0 + 6.0 * sin(_time * 5.0)), 0)
		_star.draw_colored_polygon(PackedVector2Array([edge + push + Vector2(-side * 34, 0), edge + push + Vector2(side * 12, -26), edge + push + Vector2(side * 12, 26)]), Kit.YELLOW)
		return
	var r := 26.0 + 3.0 * sin(_time * 3.0)
	_star.draw_arc(spot, r, 0.0, TAU, 40, Kit.YELLOW, 3.0, true)
	for i in 4:
		var way := Vector2.from_angle(i * PI / 2.0 + PI / 4.0)
		_star.draw_line(spot + way * (r + 4.0), spot + way * (r + 14.0), Kit.YELLOW, 3.0, true)
	_star.draw_circle(spot, 3.5, Color.WHITE)
	var font: Font = Kit.theme().get_font("font", "Nom")
	_star.draw_string_outline(font, spot + Vector2(44, 9), "Temirqoziq", HORIZONTAL_ALIGNMENT_LEFT, -1, 26, 8, Kit.DARK)
	_star.draw_string(font, spot + Vector2(44, 9), "Temirqoziq", HORIZONTAL_ALIGNMENT_LEFT, -1, 26, Kit.YELLOW)
