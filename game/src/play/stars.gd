class_name StarPlay
extends Play
## The night of Mirzo Salim: the Seven Bandits in the real sky of 1449, the two
## at the edge of the ladle, and the line that leads to the star that stays.

const SHAPE := ["benetnash", "mizar", "aliot", "megrez", "fekda", "merak", "dubhe", "megrez"]
const TOUCH := 58.0 # pixels round a star
const HELP := 9.0 # seconds until the right ones begin to beat

var _stars := {} # name -> direction in the world
var _turn := Vector2(0.12, 0.0) # pitch and yaw of the eyes
var _step := 0 # 0 find the seven, 1 press the two, 2 press the one
var _picked := {}
var _seen := 0.0
var _time := 0.0
var _line := 0.0 # how far the line has run
var _down := Vector2.INF
var _gone := 0.0
var _face := Control.new()


func begin() -> void:
	var world := game.world
	world.stage.clear()
	world.show_hour(90.3)
	for name: String in world.heaven.named:
		_stars[name] = (world.hour.stars() * Vector3(world.heaven.named[name][0], world.heaven.named[name][1], world.heaven.named[name][2])).normalized()
	var north: Vector3 = _stars.temirqoziq
	_turn.y = atan2(-north.x, -north.z) + 0.75
	_look()
	task(Loc.t("oyin.yulduz_1"))


func dress() -> void:
	_face.set_anchors_preset(Control.PRESET_FULL_RECT)
	_face.mouse_filter = Control.MOUSE_FILTER_STOP
	_face.draw.connect(_draw_sky)
	_face.gui_input.connect(_input_sky)
	add_child(_face)
	move_child(_face, 0)


func _look() -> void:
	var world := game.world
	world.look(world.ground.spot(world.rider.place) + Vector3(0, 3.1, 0), _turn, 58.0)


func _input_sky(e: InputEvent) -> void:
	if e is InputEventMouseMotion and e.button_mask & MOUSE_BUTTON_MASK_LEFT:
		_gone += e.relative.length()
		turn(e.relative)
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		if e.pressed:
			_down = e.position
			_gone = 0.0
		elif _gone < 18.0:
			press(e.position)


## The eyes follow the finger as if it held the sky.
func turn(by: Vector2) -> void:
	_turn.x = clampf(_turn.x + by.y * 0.0021, -0.1, 1.45)
	_turn.y += by.x * 0.0021 / maxf(cos(_turn.x), 0.3)
	_look()


## Where a star stands on the screen; INF behind the eyes.
func at(name: String) -> Vector2:
	var cam := game.world.rig.camera
	var far: Vector3 = cam.global_position + _stars[name] * 300.0
	return Vector2.INF if cam.is_position_behind(far) else cam.unproject_position(far)


func tick(delta: float) -> void:
	_time += delta
	_face.queue_redraw()
	if _step == 0:
		var room := Rect2(Vector2.ZERO, size).grow(-40.0)
		var all: bool = SHAPE.all(func(n: String) -> bool: return room.has_point(at(n)))
		_seen = _seen + delta if all else 0.0
		if _seen > 0.7:
			_next(1)
			Sound.play("tovush/qongiroq_kichik_1", 0.8)
	elif _step == 2:
		_line = minf(_line + delta * 0.55, 1.0)


func press(spot: Vector2) -> void:
	var best := ""
	var least := TOUCH
	for name: String in _stars:
		var far := at(name).distance_to(spot)
		if far < least:
			least = far
			best = name
	if best == "" or _step == 0:
		return
	if _step == 1:
		if best in ["merak", "dubhe"]:
			_picked[best] = true
			Sound.play("tovush/qongiroq_kichik_1", 0.8, 1.0 + 0.2 * _picked.size())
			if _picked.size() == 2:
				_next(2)
		else:
			says(Loc.t("oyin.yulduz_" + best))
	elif best == "temirqoziq":
		_picked[best] = true
		Sound.play("tovush/qongiroq_katta_1", 0.9)
		says(Loc.t("oyin.yulduz_topildi"), Kit.YELLOW)
		_step = 3
		await game.get_tree().create_timer(0.05 if DisplayServer.get_name() == "headless" else 2.0).timeout
		end(GOOD)
	elif not _picked.has(best):
		says(Loc.t("oyin.yulduz_" + best))


func _next(step: int) -> void:
	_step = step
	_time = 0.0
	task(Loc.t("oyin.yulduz_%d" % (step + 1)))


func _draw_sky() -> void:
	var gold := Color(1.0, 0.86, 0.45)
	if _step >= 1:
		for i in SHAPE.size() - 1:
			_join(at(SHAPE[i]), at(SHAPE[i + 1]), Color(gold, 0.55 * minf(_time * 1.5, 1.0) if _step == 1 else 0.4))
	for name: String in _picked:
		if at(name) != Vector2.INF:
			Nudge.star(_face, at(name), 24.0, _time)
	if _step == 1 and _time > HELP:
		for name: String in ["merak", "dubhe"]:
			_beat(at(name))
	if _step >= 2:
		# Five times the way from one to the other: the star that stays
		var a := at("dubhe")
		var b := at("temirqoziq")
		if a != Vector2.INF and b != Vector2.INF:
			var dots := 26
			for i in int(dots * _line):
				_face.draw_circle(a.lerp(b, (i + 1.0) / (dots + 1.0)), 3.2, Color(gold, 0.85))
		if _step == 2 and _time > HELP:
			_beat(b)


func _join(a: Vector2, b: Vector2, tone: Color) -> void:
	if a != Vector2.INF and b != Vector2.INF:
		var dir := (b - a).normalized() * 12.0
		_face.draw_line(a + dir, b - dir, tone, 3.0, true)


func _beat(spot: Vector2) -> void:
	if spot != Vector2.INF:
		var run := fmod(_time * 0.8, 1.0)
		_face.draw_arc(spot, 14.0 + 34.0 * run, 0.0, TAU, 40, Color(1.0, 0.86, 0.45, 1.0 - run), 4.0, true)
