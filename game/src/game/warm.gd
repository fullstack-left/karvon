class_name Warm
extends CanvasLayer
## The first seconds: everything a journey will need is read and drawn once
## behind the title picture. Later no face, town or shader has to be fetched in
## the middle of a scene, which is what used to freeze the picture.

const TOWNS := ["samarqand", "buxoro"]

var game: Game
var _steps: Array[Callable] = []
var _all := 0
var _bar := ProgressBar.new()
var _rest := 0 # frames to let the last step be drawn


func _init(owner_game: Game) -> void:
	game = owner_game
	layer = 9


func _ready() -> void:
	var cloth := ColorRect.new()
	cloth.color = Color("#1B1220")
	cloth.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(cloth)
	var picture := TextureRect.new()
	picture.texture = load("res://assets/brend/yuklanish.png")
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 90)
	add_child(picture)
	_bar.show_percentage = false
	_bar.theme = Kit.theme()
	add_child(_bar)
	_bar.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	_bar.offset_left = 380
	_bar.offset_right = -380
	_bar.offset_top = -64
	_bar.offset_bottom = -44
	_plan()
	_all = _steps.size()


func _plan() -> void:
	var faces := {}
	for who: String in game.talk.people:
		faces[game.model(who)] = true
	for who: String in ["qaroqchi", "qaroqchi_2", "qoriqchi", "qoriqchi_2", "ayol", "dehqon", "usta", "chol", "savdogar", "savdogar_2"]:
		faces[who] = true
	for face: String in faces:
		_steps.append(Person.warm.bind(face))
	var world := game.world
	for town: String in TOWNS:
		_steps.append(world.enter.bind(town))
	_steps.append(world.traffic.warm)
	_steps.append(world.stage.speak.bind("sanjar", "karvonboshi"))
	_steps.append(func() -> void:
		world.stage.clear()
		world.put(Game.MENU_PLACE, 0.4)
		world.caravan.size_up(6, 5)
		world.caravan.crew([["sanjar", "karvonboshi"], ["xolmat", "xolmat"]])
		world.stage.block(5, "qaroqchi"))
	_steps.append(func() -> void:
		world.stage.camp([["sanjar", "karvonboshi"], ["xolmat", "xolmat"]])
		world.storm.strength = 0.5
		world.storm.visible = true)
	_steps.append(func() -> void:
		world.storm.strength = 0.0
		world.stage.clear()
		world.caravan.size_up(0, 0))


func _process(_delta: float) -> void:
	_bar.value = 100.0 * (_all - _steps.size()) / maxi(_all, 1)
	if _rest > 0:
		_rest -= 1
		return
	if _steps.is_empty():
		queue_free()
		game.begin()
		return
	_steps.pop_front().call()
	_rest = 2 if _steps.size() < TOWNS.size() + 4 else 0
