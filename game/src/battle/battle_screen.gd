class_name BattleScreen
extends Screen
## Fingers and eyes for a Battle: a stick on the left, blade, shield and bow on
## the right, all of them at once. On a computer: WASD, the left mouse button
## or space, the right one or shift, F.

signal over

const STICK := 84.0
const BACK := 7.9 # the camera behind the leader, metres
const TALL := 5.7
const CHANCE := 6.0 # seconds in which he may still leave it to the guards

var battle: Battle
var skipped := false
var _finger := -1
var _origin := Vector2.ZERO
var _knob := Vector2.ZERO
var _held := {} # finger -> button
var _buttons := {} # name -> [middle from the lower right corner, radius, picture]
var _pics := {} # name -> Texture2D, held here because the painting itself does not hold them
var _word: Label
var _out: Button
var _order: Button # what the guards do now, the next thing at a touch
var _rest: Control # the battle stands still
var _word_left := 0.0
var _eye := Vector3.INF
var _time := 0.0


func _init(owner_game: Game, fight: Battle) -> void:
	super(owner_game)
	battle = fight
	battle.word = func(key: String) -> void: says(Loc.t(key), Kit.YELLOW if key in ["jangda.qaytdi", "jangda.qaytardi", "jangda.qochdi"] else Kit.LIGHT)
	in_the_open = true
	_buttons = {"zarba": [Vector2(-122, -128), 84.0, "qilich"], "qalqon": [Vector2(-292, -92), 62.0, "sovut"], "kamon": [Vector2(-262, -236), 56.0, "kamon"], "chap": [Vector2(-106, -290), 50.0, ""]}
	for name: String in ["qilich", "sovut", "kamon", "yuk", "saroy", "karvonboshi", "odamlar"]:
		_pics[name] = load("res://assets/ui/rasm/%s.png" % name)


func _build() -> void:
	_word = Kit.small(Kit.label("", "Sarlavha", HORIZONTAL_ALIGNMENT_CENTER), 34) as Label
	_word.add_theme_constant_override("outline_size", 12)
	_word.add_theme_color_override("font_outline_color", Kit.DARK)
	_word.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_word)
	_word.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	_word.offset_top = 104
	_word.offset_bottom = 160
	_out = Kit.small(Kit.button(Loc.t("jangda.topshir"), "TugmaKul", back, "", 72), 21) as Button
	add_child(_out)
	_out.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_out.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_out.position += Vector2(-18 - game.safe.y, 14)
	_order = Kit.small(Kit.button("", "TugmaNil", next_order, "qoriqchi_oq", 64), 21) as Button
	add_child(_order)
	_order.position = Vector2(22 + game.safe.x, 116)
	_order.visible = battle.ours.any(func(f: Fighter) -> bool: return not f.led) or battle.k.guards > 0
	_tell()
	_rest = Kit.panel("Oyna", Kit.margins(Kit.column([
		Kit.label(Loc.t("jangda.toxtadi"), "Sarlavha", HORIZONTAL_ALIGNMENT_CENTER),
		Kit.button(Loc.t("jangda.davom"), "", _pause.bind(false)),
		Kit.button(Loc.t("jangda.chekin"), "TugmaKul", _give_up),
		Kit.label(Loc.t("jangda.chekin_izoh"), "Izoh", HORIZONTAL_ALIGNMENT_CENTER)], 14), 36, 28, 36, 28))
	add_child(_rest)
	_rest.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	_rest.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_rest.grow_vertical = Control.GROW_DIRECTION_BOTH
	_rest.visible = false


## In the first moments the guards may settle it without him, by the number he
## was shown. Later he can only stop to breathe, or give up.
func back() -> void:
	if _time < CHANCE:
		skipped = true
		over.emit()
	else:
		_pause(not _rest.visible)


func _pause(on: bool) -> void:
	_rest.visible = on
	_held.clear()
	_finger = -1
	_knob = Vector2.ZERO


func _give_up() -> void:
	_pause(false)
	battle.decide(false)


const ORDERS := ["saf", "hujum", "yonimda"]


func next_order() -> void:
	battle.order = ORDERS[(ORDERS.find(battle.order) + 1) % ORDERS.size()]
	_tell()
	says(Loc.t("jangda.buyruq_" + battle.order), Kit.YELLOW, 1.4)
	Sound.play("tovush/shox", 0.35, 1.25)


func _tell() -> void:
	_order.text = Loc.t("jangda.tugma_" + battle.order)


func says(text: String, tone := Kit.LIGHT, seconds := 1.9) -> void:
	_word.text = text
	_word.add_theme_color_override("font_color", tone)
	_word_left = seconds


# --- fingers ----------------------------------------------------------------

func _input(event: InputEvent) -> void:
	if _rest.visible:
		return
	if event is InputEventScreenTouch:
		if event.pressed:
			var name := _hit(event.position)
			if name != "":
				_held[event.index] = name
				_press(name)
				get_viewport().set_input_as_handled()
			elif _finger < 0 and event.position.x < size.x * 0.5 and event.position.y > size.y * 0.2:
				_finger = event.index
				_origin = Vector2(clampf(event.position.x, STICK + 12.0, size.x), clampf(event.position.y, 0.0, size.y - STICK - 12.0))
				_knob = Vector2.ZERO
		else:
			_held.erase(event.index)
			if event.index == _finger:
				_finger = -1
				_knob = Vector2.ZERO
	elif event is InputEventScreenDrag and event.index == _finger:
		_knob = ((event.position - _origin) / STICK).limit_length(1.0)
	elif event is InputEventMouseButton and event.device != InputEvent.DEVICE_ID_EMULATION and event.pressed and event.button_index == MOUSE_BUTTON_LEFT and not DisplayServer.is_touchscreen_available():
		if not get_global_rect().has_point(event.position) or event.position.y > 90.0:
			battle.captain.strike()
	elif event is InputEventKey and event.pressed and not event.echo:
		match event.physical_keycode:
			KEY_SPACE, KEY_J: battle.captain.strike()
			KEY_F, KEY_K: battle.captain.shoot()
			KEY_Q, KEY_C, KEY_L: battle.captain.dodge()
			KEY_E, KEY_TAB: next_order()


func _hit(at: Vector2) -> String:
	for name: String in _buttons:
		if at.distance_to(_at(name)) < _buttons[name][1] + 14.0:
			return name
	return ""


func _at(name: String) -> Vector2:
	return size + _buttons[name][0] - Vector2(game.safe.y, 0)


func _press(name: String) -> void:
	match name:
		"zarba": battle.captain.strike()
		"kamon": battle.captain.shoot()
		"chap": battle.captain.dodge()


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT or what == NOTIFICATION_APPLICATION_PAUSED:
		if _rest != null and _time >= CHANCE:
			_pause(true)


# --- time -------------------------------------------------------------------

func _process(delta: float) -> void:
	delta = minf(delta, 0.05)
	if _rest.visible:
		return
	if _time < CHANCE and _time + delta >= CHANCE:
		_out.text = "II"
	_time += delta
	_word_left -= delta
	_word.modulate.a = clampf(_word_left * 2.0, 0.0, 1.0)
	var want := _knob
	var keys := Vector2(
		float(Input.is_physical_key_pressed(KEY_D)) - float(Input.is_physical_key_pressed(KEY_A)),
		float(Input.is_physical_key_pressed(KEY_S)) - float(Input.is_physical_key_pressed(KEY_W)))
	if keys != Vector2.ZERO:
		want = keys.normalized()
	if DisplayServer.get_name() != "headless":
		battle.stick = Vector2(-want.y, -want.x).rotated(sight())
		battle.shield = "qalqon" in _held.values() or Input.is_physical_key_pressed(KEY_SHIFT) or not DisplayServer.is_touchscreen_available() and Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT)
	battle.tick(delta)
	_look(delta)
	queue_redraw()


## Which way the camera looks: the way the caravan goes, but before a fort
## along the wall, so that one sees the gate and those who come for it.
func sight() -> float:
	return battle.way + (2.0 if battle.mode == "qala" else 0.0)


## Behind and above him.
func _look(delta: float) -> void:
	var world := game.world
	var ahead := Vector2.from_angle(sight())
	var goal := world.ground.spot(battle.hero.place.lerp(battle.middle, 0.2 if not battle.raid else 0.0)) + Vector3(0, 1.0, 0)
	_eye = goal if _eye == Vector3.INF else _eye.lerp(goal, 1.0 - exp(-7.0 * delta))
	var high := 2.6 if battle.mode == "qala" else 0.0 # the gate is tall
	var from := _eye - Vector3(ahead.x, 0, -ahead.y) * (BACK + high) + Vector3.UP * (TALL - 1.0 + high)
	from.y = maxf(from.y, world.ground.height(Vector2(from.x, -from.z)) + 1.6)
	var to := _eye + Vector3(ahead.x, 0, -ahead.y) * 1.6 - from
	if battle.shake > 0.0:
		from += Vector3(sin(_time * 61.0), sin(_time * 53.0), 0) * 0.06 * battle.shake
	world.look(from, Vector2(atan2(to.y, Vector2(to.x, to.z).length()), atan2(-to.x, -to.z)), 54.0)


# --- what is painted --------------------------------------------------------

func _draw() -> void:
	if battle.hero == null:
		return
	_bars()
	_top()
	if _finger >= 0:
		var ring := Kit.icon_texture("joystik_asos")
		var hand := Kit.icon_texture("joystik_dasta")
		draw_texture(ring, _origin - ring.get_size() / 2.0)
		draw_texture(hand, _origin + _knob * STICK * 0.75 - hand.get_size() / 2.0)
	elif DisplayServer.is_touchscreen_available():
		var ring := Kit.icon_texture("joystik_asos")
		draw_texture(ring, Vector2(190 + game.safe.x, size.y - 170) - ring.get_size() / 2.0, Color(1, 1, 1, 0.45))
	for name: String in _buttons:
		var at := _at(name)
		var r: float = _buttons[name][1]
		var on := name in _held.values()
		var dull := name == "kamon" and battle.arrows < 1
		draw_circle(at, r + 5.0, Color(Kit.LIGHT, 0.85))
		draw_circle(at, r, {"zarba": Kit.RED, "qalqon": Kit.BLUE, "kamon": Kit.GREEN, "chap": Color("#B8801E")}[name].darkened(0.25 if on or dull else 0.0))
		var wide := r * 1.45
		dull = dull or name == "chap" and battle.captain._roll > 0.0
		var face: Texture2D = _pics.get(_buttons[name][2]) if name != "chap" else Kit.icon_texture("tez_oq")
		if name == "chap":
			wide = r * 1.1
		draw_texture_rect(face, Rect2(at - Vector2.ONE * wide / 2.0, Vector2.ONE * wide), false, Color(1, 1, 1, 0.4 if dull else 1.0))
		if name == "kamon":
			_text(at + Vector2(r * 0.7, -r * 0.6), str(battle.arrows), 28)


## Over every head that needs it: how much is left, and who is about to strike.
func _bars() -> void:
	var camera := game.world.rig.camera
	for f in battle.theirs + battle.ours:
		if not f.alive() or f == battle.hero:
			continue
		var over := f.node().position + Vector3.UP * (2.05 * f.body.scale.y if f.mount == null else 3.0)
		if camera.is_position_behind(over):
			_edge(f, camera)
			continue
		var at := camera.unproject_position(over)
		if at.x < 0.0 or at.x > size.x or at.y > size.y:
			_edge(f, camera)
			continue
		if f.shown > 0.0 or f.kind == "boshliq":
			draw_rect(Rect2(at.x - 31, at.y - 5, 62, 9), Color(Kit.DARK, 0.75))
			draw_rect(Rect2(at.x - 29, at.y - 3, 58.0 * maxf(0.0, f.hp / f.most), 5), Color("#E8443A") if f.enemy else Color("#62C46B"))
		if f.enemy and f.mount and f.rush == 0 and f.target == battle.hero and f.far(battle.hero) < 12.0:
			draw_circle(at + Vector2(0, -26), 19.0, Color("#FF5038") if f.far(battle.hero) < 6.0 else Kit.YELLOW)
			_text(at + Vector2(0, -16), "!!", 26)
		elif f.enemy and (f.state == Fighter.WIND or f.state == Fighter.DRAW) and f.target == battle.hero:
			var t := 1.0 - clampf(f.clock / f.spec.wind, 0.0, 1.0)
			draw_circle(at + Vector2(0, -26), 17.0, Color(Kit.DARK, 0.7))
			draw_arc(at + Vector2(0, -26), 17.0, -PI / 2.0, -PI / 2.0 + TAU * t, 24, Kit.YELLOW if t < 0.7 else Color("#FF5038"), 6.0, true)
			_text(at + Vector2(0, -16), "!", 26)
		elif f.state == Fighter.LIFT:
			var t := 1.0 - clampf(f.clock / float(battle.book.steal), 0.0, 1.0)
			draw_arc(at + Vector2(0, -26), 20.0, 0.0, TAU, 28, Color(Kit.DARK, 0.7), 9.0, true)
			draw_arc(at + Vector2(0, -26), 20.0, -PI / 2.0, -PI / 2.0 + TAU * t, 28, Kit.YELLOW, 6.0, true)
			draw_texture_rect(Kit.icon_texture("tuya_oq"), Rect2(at + Vector2(-14, -40), Vector2(28, 28)), false)
		elif f.laden:
			draw_texture_rect(_pics.yuk, Rect2(at + Vector2(-20, -44), Vector2(40, 40)), false)


## Somebody outside the picture who matters: a dart at the edge points at him.
func _edge(f: Fighter, camera: Camera3D) -> void:
	if not f.enemy or not (f.laden or f.state == Fighter.LIFT or f.target == battle.hero):
		return
	var off := (f.place - battle.hero.place).rotated(-sight())
	var turn := Vector2(-off.y, -off.x).normalized()
	var at := size / 2.0 + turn * minf(size.x / 2.0 / maxf(absf(turn.x), 0.01), size.y / 2.0 / maxf(absf(turn.y), 0.01)) * 0.9
	var tone := Kit.YELLOW if f.laden or f.state == Fighter.LIFT else Color("#FF5038")
	draw_colored_polygon(PackedVector2Array([at + turn * 22.0, at + turn.orthogonal() * 15.0 - turn * 8.0, at - turn.orthogonal() * 15.0 - turn * 8.0]), tone)


func _top() -> void:
	var left := 24.0 + game.safe.x
	draw_texture_rect(_pics.karvonboshi if not Outlaw.on(battle.k) else _pics.odamlar, Rect2(left, 12, 78, 78), false)
	draw_rect(Rect2(left + 84, 30, 286, 28), Color(Kit.DARK, 0.8))
	var part := maxf(0.0, battle.hero.hp / battle.hero.most)
	draw_rect(Rect2(left + 88, 34, 278.0 * part, 20), Color("#62C46B") if part > 0.35 else Color("#E8443A"))
	for i in battle.packs.size() if not battle.raid else 0:
		var tone := Color.WHITE if battle.packs[i] == 0 else (Kit.YELLOW if battle.packs[i] == 1 else Color(0.25, 0.2, 0.3, 0.8))
		if battle.packs[i] == 1:
			tone.a = 0.55 + 0.45 * sin(_time * 9.0)
		draw_texture_rect(Kit.icon_texture("tuya_oq") if battle.mode != "qala" else _pics.saroy, Rect2(left + 88 + i * 46, 62, 40, 40), false, tone)
	var there := battle.coming.size() + battle.theirs.filter(func(f: Fighter) -> bool: return f.alive()).size()
	draw_texture_rect(Kit.icon_texture("xavf_oq"), Rect2(size.x / 2.0 - 52, 18, 50, 50), false)
	_text(Vector2(size.x / 2.0 + 24, 56), str(there), 42)


func _text(at: Vector2, words: String, big: int) -> void:
	var font: Font = Kit.theme().get_font("font", "Nom")
	var wide := font.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, big).x
	draw_string_outline(font, at - Vector2(wide / 2.0, 0), words, HORIZONTAL_ALIGNMENT_LEFT, -1, big, 8, Kit.DARK)
	draw_string(font, at - Vector2(wide / 2.0, 0), words, HORIZONTAL_ALIGNMENT_LEFT, -1, big, Kit.LIGHT)
