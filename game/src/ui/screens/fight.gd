class_name FightScreen
extends Screen
## Over the fight: the chance at the top, three answers below, a rope that
## burns down between them. Which answer fits which blow stands on the button.

signal answered(what: String)

const ANSWERS := ["qalqon", "saf", "hamla"]

var chance: Callable
var _was := 0
var _word := ""
var _tone := Kit.LIGHT
var _left := 0.0
var _all := 1.0
var _open := false
var _picked := ""
var _bar: Control


func _init(owner_game: Game, how_likely: Callable) -> void:
	super(owner_game)
	in_the_open = true
	chance = how_likely
	_was = _now()
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _now() -> int:
	return roundi(clampf(chance.call(), 0.0, 1.0) * 100.0)


## Waits for a button. "" if the rope has burnt down.
func ask(seconds: float) -> String:
	if DisplayServer.get_name() == "headless":
		seconds *= 0.05
	_all = seconds
	_left = seconds
	_picked = ""
	_open = true
	refresh()
	return await answered


func warn(text: String) -> void:
	_word = text
	_tone = Kit.LIGHT


## What the last answer was worth.
func show_result(how: int, move: String) -> void:
	_word = Loc.t(["jang.xato", "jang.kutding", "jang.togri"][how + 1], {"nima": Loc.t("jang.%s_edi" % move)})
	_tone = [Color("#FF9A8A"), Kit.LIGHT, Color("#9BE8A6")][how + 1]
	refresh()
	_was = _now()


func _process(delta: float) -> void:
	if not _open:
		return
	_left -= delta
	if is_instance_valid(_bar):
		_bar.queue_redraw()
	if _left <= 0.0:
		_answer("")


func _answer(what: String) -> void:
	if not _open:
		return
	_open = false
	_picked = what
	refresh()
	answered.emit(what)


func _build() -> void:
	var now := _now()
	var number := Kit.small(Kit.label("%d%%" % now, "RaqamKatta"), 58)
	var top: Array = [Kit.icon("xavf_oq", 52), Kit.label(Loc.t("jang.ehtimol"), "Nom"), number]
	if now != _was:
		top.append(Trend.tag((now - _was) / 100.0, 30, true))
	var head := Kit.panel("Tasma", Kit.margins(Kit.row(top, 14, BoxContainer.ALIGNMENT_CENTER), 26, 0, 26, 8))
	head.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	var word := Kit.small(Kit.label(_word, "Sarlavha", HORIZONTAL_ALIGNMENT_CENTER), 40)
	word.add_theme_color_override("font_color", _tone)
	word.add_theme_constant_override("outline_size", 12)
	word.add_theme_color_override("font_outline_color", Kit.DARK)
	_bar = Control.new()
	_bar.custom_minimum_size = Vector2(0, 22)
	_bar.draw.connect(_draw_rope)
	var row := Kit.row([], 18)
	for what: String in ANSWERS:
		row.add_child(Kit.wide(_button(what)))
	var low := Kit.margins(Kit.column([word, _bar, row], 8), 60 + game.safe.x, 0, 60 + game.safe.y, 20)
	var all := Kit.column([head, Kit.space(), low], 0)
	all.set_anchors_preset(Control.PRESET_FULL_RECT)
	all.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(all)


func _button(what: String) -> Button:
	var words := Kit.column([Kit.small(Kit.label(Loc.t("jang." + what), "Nom"), 32), Kit.small(Kit.label(Loc.t("jang.%s_izoh" % what), "Izoh"), 21)], -8, BoxContainer.ALIGNMENT_CENTER)
	var face := Control.new()
	face.custom_minimum_size = Vector2(84, 84)
	face.draw.connect(_draw_sign.bind(face, what))
	var inside := Kit.margins(Kit.row([face, words], 12), 16, 4, 8, 12)
	inside.set_anchors_preset(Control.PRESET_FULL_RECT)
	Kit.mute(inside)
	var b := Kit.button("", {"qalqon": "TugmaNil", "saf": "TugmaYashil", "hamla": ""}[what], _answer.bind(what), "", 112)
	b.disabled = not _open
	b.modulate.a = 1.0 if _open or _picked == what else 0.45
	b.add_child(inside)
	return b


## Time is a rope that burns from right to left.
func _draw_rope() -> void:
	var part := clampf(_left / _all, 0.0, 1.0) if _open else 0.0
	var y := _bar.size.y / 2.0
	_bar.draw_line(Vector2(0, y), Vector2(_bar.size.x, y), Color(Kit.DARK, 0.6), 12.0)
	var till := _bar.size.x * part
	var x := 0.0
	while x < till:
		_bar.draw_line(Vector2(x, y + 5), Vector2(minf(x + 9.0, till), y - 5), Kit.YELLOW if int(x / 12.0) % 2 == 0 else Kit.RED, 7.0, true)
		x += 12.0
	if part > 0.0:
		_bar.draw_circle(Vector2(till, y), 11.0, Color("#FF8A2A"))
		_bar.draw_circle(Vector2(till, y), 6.0, Color("#FFF0B0"))


## A shield, three spears side by side, a sabre that points ahead.
static func _draw_sign(on: Control, what: String) -> void:
	var c := on.size / 2.0
	var ink := Kit.LIGHT
	match what:
		"qalqon":
			on.draw_circle(c, 36.0, ink)
			on.draw_circle(c, 28.0, Kit.BLUE)
			on.draw_circle(c, 10.0, Kit.YELLOW)
			for i in 6:
				on.draw_circle(c + Vector2.from_angle(TAU * i / 6.0) * 20.0, 4.0, ink)
		"saf":
			for i in 3:
				var x := c.x + (i - 1) * 24.0
				on.draw_line(Vector2(x, c.y + 38.0), Vector2(x, c.y - 18.0), ink, 6.0, true)
				on.draw_colored_polygon(PackedVector2Array([Vector2(x, c.y - 42.0), Vector2(x + 9.0, c.y - 18.0), Vector2(x - 9.0, c.y - 18.0)]), Kit.YELLOW)
		"hamla":
			var blade := PackedVector2Array()
			for i in 9: # the back of the blade, then its edge
				var t := i / 8.0
				blade.append(c + Vector2(lerpf(-24.0, 40.0, t), lerpf(26.0, -30.0, t) + 13.0 * sin(t * PI)))
			for i in 9:
				var t := 1.0 - i / 8.0
				blade.append(c + Vector2(lerpf(-24.0, 40.0, t), lerpf(26.0, -30.0, t) + 13.0 * sin(t * PI) - 11.0 * sin((1.0 - t * t) * PI / 2.0)))
			on.draw_colored_polygon(blade, ink)
			on.draw_line(c + Vector2(-32, 12), c + Vector2(-14, 32), Kit.YELLOW, 7.0, true)
			on.draw_line(c + Vector2(-23, 24), c + Vector2(-36, 36), Kit.YELLOW, 8.0, true)


func back() -> void:
	pass
