class_name WrestlePlay
extends Play
## Bahrom in the ring. Three times a ring closes round them: whoever presses
## when it lies on the golden one throws the other. Two of three win.

const TIMES := [1.75, 1.45, 1.2] # seconds for the ring to close
const GOLD := 78.0
const FROM := 300.0
const NEAR := 24.0 # pixels beside the gold that still count

var _round := 0
var _won := 0
var _size := FROM
var _rest := 1.6 # before the next one begins
var _open := false
var _face := Control.new()
var _bahrom: Person
var _other: Person


func _init(owner_game: Game) -> void:
	super(owner_game)
	skipped = GOOD


func begin() -> void:
	game.world.stage.dress("kurash")
	_bahrom = game.world.stage.scenery.people[0]
	_other = game.world.stage.scenery.people[1]
	task(Loc.t("oyin.kurash"))


func dress() -> void:
	_face.set_anchors_preset(Control.PRESET_FULL_RECT)
	_face.mouse_filter = Control.MOUSE_FILTER_STOP
	_face.draw.connect(_draw_ring)
	_face.gui_input.connect(func(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			press())
	add_child(_face)
	move_child(_face, 0)


func tick(delta: float) -> void:
	_face.queue_redraw()
	if not _open:
		_rest -= delta
		if _rest <= 0.0:
			if _round >= TIMES.size():
				end(GOOD if _won >= 2 else BAD)
				return
			_open = true
			_size = FROM
		return
	_size -= (FROM - 20.0) / TIMES[_round] * delta
	if _size <= 34.0:
		_count(false)


## The thumb came down.
func press() -> void:
	if _open:
		_count(absf(_size - GOLD) <= NEAR)


func _count(well: bool) -> void:
	_open = false
	_round += 1
	_won += int(well)
	Sound.any("tovush/qop", 2, 1.0)
	var last := _round >= TIMES.size()
	says(Loc.t("oyin.kurash_ha" if well else "oyin.kurash_yoq"), Color("#9BE8A6") if well else Color("#FF9A8A"), 1.4)
	_rest = 1.7 if last else 1.2
	if not is_instance_valid(_bahrom):
		return
	# The one who is stronger drives the other back
	var push := (_other.position - _bahrom.position).normalized() * (0.32 if well else -0.28)
	var move := create_tween().set_parallel().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	for p in [_bahrom, _other]:
		move.tween_property(p, "position", p.position + push, 0.35)
	if last:
		(_other if _won >= 2 else _bahrom).play("yiqilish", 0.1, 1.2)
		(_bahrom if _won >= 2 else _other).play("silkish", 0.5)
		for p: Person in game.world.stage.scenery.people.slice(2):
			p.play("silkish", 0.3, randf_range(0.9, 1.2))


func _draw_ring() -> void:
	var c := Vector2(size.x / 2.0, size.y * 0.47)
	for i in TIMES.size(): # how the rounds went
		var spot := Vector2(size.x / 2.0 + (i - 1) * 46.0, 108.0)
		_face.draw_circle(spot, 14.0, Color(Kit.DARK, 0.7))
		if i < _round:
			_face.draw_circle(spot, 9.0, Kit.LIGHT)
	if not _open:
		return
	_face.draw_arc(c, GOLD, 0.0, TAU, 64, Color(Kit.DARK, 0.55), 30.0, true)
	_face.draw_arc(c, GOLD, 0.0, TAU, 64, Kit.YELLOW, 12.0, true)
	var near := absf(_size - GOLD) <= NEAR
	_face.draw_arc(c, _size, 0.0, TAU, 72, Color("#9BE8A6") if near else Kit.LIGHT, 9.0, true)
