class_name Play
extends Screen
## A scene that is played, not read: carvings by torch light, a star, a trail in
## the sand. It ends with "yaxshi" or "yomon"; what that means is up to the
## quest (data/story.json: "play"). Nobody gets stuck: every one can be left by
## the button at the side, and then it ends the way it would for a beginner.

signal over(how: String)

const GOOD := "yaxshi"
const BAD := "yomon"

var skipped := GOOD # what leaving it counts as
var _strip: Label
var _word: Label
var _word_left := 0.0
var _ended := false


static func make(game: Game, what: String) -> Play:
	match what:
		"kurash": return WrestlePlay.new(game)
		"devor": return WallPlay.new(game)
		"yulduz": return StarPlay.new(game)
		"iz": return TrackPlay.new(game)
		"qongiroq": return BellPlay.new(game)
		"oq_ot": return HorsePlay.new(game)
		"ombor": return StorePlay.new(game)
		"qoy": return SheepPlay.new(game)
		"razvedka": return ScoutPlay.new(game)
	push_error("bunday o'yin yo'q: " + what)
	return null


## Plays it from beginning to end; the caravan stands where it stood.
static func run(game: Game, what: String) -> String:
	var world := game.world
	var place := world.rider.place
	var way := world.rider.heading
	var town := not world.town_view.is_empty()
	var p := make(game, what)
	game.held = true
	var locked := game.touch.locked
	game.touch.release() # here one rides by hand
	world.timeless = true
	game.open(p)
	p.begin()
	var how: String = await p.over
	p.leave()
	game.close(p)
	game.hud.visible = false
	game.riding_play = false
	world.timeless = false
	world.show_hour(-1.0)
	if town:
		game.come_to_town()
	else:
		world.stage.clear()
		game.stand_on_road(place, way)
		if locked: # and the ride goes on as it was
			game.touch.lock()
	game.held = false
	return how


func _init(owner_game: Game) -> void:
	super(owner_game)
	in_the_open = true
	mouse_filter = Control.MOUSE_FILTER_IGNORE


## Puts the scene up; the window is open already.
func begin() -> void:
	pass


## Takes away what `begin` has put into the world.
func leave() -> void:
	pass


func end(how: String) -> void:
	if not _ended:
		_ended = true
		over.emit(how)


## One line at the top: what is to be done now.
func task(text: String) -> void:
	if _strip:
		_strip.text = text


## A word in the middle that fades: what just happened, or what a friend says.
func says(text: String, tone := Kit.LIGHT, seconds := 3.2) -> void:
	_word.text = text
	_word.add_theme_color_override("font_color", tone)
	_word_left = seconds


func _build() -> void:
	_strip = Kit.label("", "NomQora", HORIZONTAL_ALIGNMENT_CENTER)
	var paper := Kit.panel("Xabar", Kit.margins(_strip, 14, 0, 14, 0))
	Kit.mute(paper)
	add_child(paper)
	paper.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	paper.grow_horizontal = Control.GROW_DIRECTION_BOTH
	paper.position.y = 14
	_word = Kit.small(Kit.label("", "Sarlavha", HORIZONTAL_ALIGNMENT_CENTER), 34) as Label
	_word.add_theme_constant_override("outline_size", 12)
	_word.add_theme_color_override("font_outline_color", Kit.DARK)
	_word.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_word)
	_word.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	_word.offset_top = -200
	_word.offset_bottom = -140
	var out := Kit.small(Kit.button(Loc.t("oyin.otkaz"), "TugmaKul", func() -> void: end(skipped), "", 58), 22) as Button
	add_child(out)
	out.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	out.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	out.grow_vertical = Control.GROW_DIRECTION_BEGIN
	out.position += Vector2(-16 - game.safe.y, -16)
	dress()


## What else this one shows.
func dress() -> void:
	pass


func _process(delta: float) -> void:
	_word_left -= delta
	_word.modulate.a = clampf(_word_left * 1.6, 0.0, 1.0)
	if not _ended:
		tick(delta)


func tick(_delta: float) -> void:
	pass


func back() -> void:
	end(skipped)


## A rope that burns: time left, 0..1. Drawn on `on`, `wide` pixels long.
static func burn(on: Control, at: Vector2, wide: float, part: float) -> void:
	on.draw_line(at, at + Vector2(wide, 0), Color(Kit.DARK, 0.6), 12.0)
	var till := wide * clampf(part, 0.0, 1.0)
	var x := 0.0
	while x < till:
		on.draw_line(at + Vector2(x, 5), at + Vector2(minf(x + 9.0, till), -5), Kit.YELLOW if int(x / 12.0) % 2 == 0 else Kit.RED, 7.0, true)
		x += 12.0
	if part > 0.0:
		on.draw_circle(at + Vector2(till, 0), 10.0, Color("#FF8A2A"))
		on.draw_circle(at + Vector2(till, 0), 5.0, Color("#FFF0B0"))
