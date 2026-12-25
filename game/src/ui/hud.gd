class_name Hud
extends Control
## What hangs from the caravan rope while riding: water, the way and its days,
## the day, the map; below, the night camp and the faster clock.

const NOTE_TIME := 4.5

var game: Game
var road := "" # the road the rope shows
var _days := 1
var _drops: Array[TextureRect] = []
var _water: Label
var _day: Label
var _rope: Control
var _fast: TextureButton
var _camp: TextureButton
var _scout: TextureButton # with a horse in the caravan, once a day
var _camp_label: Label
var _skip: Button # while a guide leads
var _raid: Button # while somebody passes who carries something
var _lit: Control
var _line: Label # under the button of the caravan
var _notes: Array = []
var _fixed := {} # label or button -> its key
var _paper: PanelContainer
var _note_icon: TextureRect
var _note_text: Label
var _note_left := 0.0


func _init(owner_game: Game) -> void:
	game = owner_game
	theme = Kit.theme()
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _ready() -> void:
	var rope := TextureRect.new()
	rope.texture = load("res://assets/ui/naqsh/arqon.res")
	rope.stretch_mode = TextureRect.STRETCH_TILE
	rope.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	rope.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(rope)
	rope.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	rope.offset_top = 14
	rope.offset_bottom = 29
	_rope = Control.new()
	_rope.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_rope.set_anchors_preset(Control.PRESET_FULL_RECT)
	_rope.draw.connect(_draw_way)
	add_child(_rope)

	var bag := _flag("osma_nil", Control.PRESET_TOP_LEFT, Vector2(20 + game.safe.x, 20))
	for i in 5:
		var drop := Kit.icon("suv_oq", 40)
		drop.position = Vector2(16 + i * 42, 20)
		drop.size = Vector2(40, 40)
		bag.add_child(drop)
		_drops.append(drop)
	_water = _under(bag, 60)
	var sun := _flag("osma_royan", Control.PRESET_TOP_RIGHT, Vector2(-184 - game.safe.y, 20))
	var disc := Kit.icon("kun_oq", 50)
	disc.position = Vector2(31, 20)
	disc.size = Vector2(50, 50)
	sun.add_child(disc)
	_day = _under(sun, 68)

	var map := Kit.button("", "KatakYashil", func() -> void: game.open(MapScreen.new(game)))
	map.size = Vector2(146, 136)
	add_child(map)
	map.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT, Control.PRESET_MODE_KEEP_SIZE)
	map.position += Vector2(-22 - game.safe.y, 40)
	var face := Kit.icon("xarita_oq", 70)
	face.position = Vector2(38, 14)
	face.size = Vector2(70, 70)
	map.add_child(face)
	_fixed[_under(map, 86)] = "xarita"

	var load := Kit.button("", "KatakNil", func() -> void: game.open(CaravanScreen.new(game) if not Outlaw.on(game.k) else DenScreen.new(game, true)))
	load.size = Vector2(146, 136)
	add_child(load)
	load.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT, Control.PRESET_MODE_KEEP_SIZE)
	load.position += Vector2(-22 - game.safe.y, 172)
	var camel := Kit.icon("tuya_oq", 70)
	camel.position = Vector2(38, 14)
	camel.size = Vector2(70, 70)
	load.add_child(camel)
	_line = _under(load, 86)
	_fixed[_line] = "karvon.nom"

	_camp = _diamond("romb_katta", Vector2(-226, -222), "qonish_oq", "", 80, func() -> void: game.stops.camp())
	_camp_label = _camp.get_child(1)
	_fixed[_camp_label] = "qonish"
	_fast = _diamond("romb_kichik", Vector2(-320, -162), "tez_oq", "4×", 50, func() -> void: game.set_fast(not game.fast))
	_fast.toggle_mode = true
	_scout = _diamond("romb_kichik", Vector2(-414, -222), "ot_oq", "", 50, func() -> void: game.stops.scout())
	_fixed[_scout.get_child(1)] = "razvedka.tugma"

	_skip = Kit.small(Kit.button("", "TugmaSariq", func() -> void: game.leader.skip(), "tez_qora", 72), 24) as Button
	_skip.visible = false
	_fixed[_skip] = "xarita.otkaz"
	add_child(_skip)
	_skip.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	_skip.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_skip.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_skip.position += Vector2(-24 - game.safe.y, -238)

	_raid = Kit.small(Kit.button("", "TugmaKul", func() -> void: game.stops.robbery.ask(), "xavf_oq", 64), 22) as Button
	_raid.visible = false
	_fixed[_raid] = "talon.tugma"
	add_child(_raid)
	_raid.set_anchors_and_offsets_preset(Control.PRESET_CENTER_LEFT)
	_raid.position = Vector2(26 + game.safe.x, 330)
	var pointer := Pointer.new(game)
	add_child(pointer)
	pointer.position = Vector2(26 + game.safe.x, 150)
	_note_icon = Kit.icon("xabar_qora", 46)
	_note_text = Kit.para("", "IzohQora", 430)
	_paper = Kit.panel("Xabar", Kit.row([_note_icon, _note_text], 14))
	_paper.visible = false
	_paper.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_paper)
	_paper.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_paper.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_paper.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_paper.offset_bottom = -14
	speak()


## The words that never change, in the chosen language.
func speak() -> void:
	for piece: Control in _fixed:
		piece.set("text", Loc.t(_fixed[piece]))
	refresh()


## A new way: the rope gets as many knots as the map promised days.
func start(new_road: String) -> void:
	road = new_road
	var k := game.k
	_days = maxi(1, ceili((k.world.map.roads[road].length - Road.SLACK) / k.world.map.speed))
	refresh()


## A line of news at the bottom. Several wait their turn.
func note(text: String, picture := "xabar", good := true) -> void:
	_notes.append([Loc.letters(text), picture, good])


func refresh() -> void:
	if game.k == null or _day == null:
		return
	var k := game.k
	var sign := Kit.icon_texture("suv_oq" if not Outlaw.on(k) else "xavf_oq")
	for d in _drops:
		d.texture = sign
	var room := roundi(k.water_room())
	for i in 5:
		_drops[i].visible = i < room
		_drops[i].modulate.a = 1.0 if i < roundi(k.water) else 0.25
	_water.text = Loc.t("suv_kun", {"n": roundi(k.water)})
	_line.text = Loc.t("karvon.nom" if not Outlaw.on(k) else "suho.toda")
	if Outlaw.on(k): # not water but the amir is what he has to think of
		_water.text = Loc.t("suho.quvgin", {"n": roundi(k.outlaw.hunt)})
		for i in 5:
			_drops[i].visible = true
			_drops[i].modulate.a = 1.0 if k.outlaw.hunt >= (i + 1) * 20.0 - 10.0 else 0.25
	_day.text = Loc.t("kun", {"n": k.day})
	_fast.set_pressed_no_signal(game.fast)
	_first_trip()
	_skip.visible = Beasts.has_guide(k) and k.state == Karvon.State.ROAD
	_raid.visible = game.stops.robbery.may()
	_scout.visible = Scout.may(k) and not game.trip.asked
	_rope.queue_redraw()


## The long way of the first trip: the clock can run, and that has to be found.
func _first_trip() -> void:
	var k := game.k
	var now: bool = not k.flags.get("tez", false) and k.quests.has(Nudge.QUEST) and not Story.is_done(k, Nudge.QUEST) \
			and k.state == Karvon.State.ROAD and game.world.clock.time > 16.0
	if now and _lit == null:
		note(Loc.t("birinchi_tez"), "tez")
		_lit = Nudge.light(_fast).get_child(-1)
	elif not now and _lit != null:
		_lit.queue_free()
		_lit = null


func _process(delta: float) -> void:
	if game.k == null:
		return
	delta /= Engine.time_scale
	_note_left -= delta
	if _note_left <= 0.0:
		_paper.visible = false
		if not _notes.is_empty() and game.windows.is_empty():
			var n: Array = _notes.pop_front()
			_note_text.text = n[0]
			_note_icon.texture = Kit.icon_texture(n[1] + "_qora")
			_note_text.add_theme_color_override("font_color", Kit.DARK if n[2] else Kit.RED)
			_paper.visible = true
			_paper.reset_size()
			_note_left = NOTE_TIME
			Sound.play("interfeys/ui_qongiroq", 0.6)
	if visible and Engine.get_process_frames() % 10 == 0:
		refresh()


func _draw_way() -> void:
	var k := game.k
	if k == null or road == "" or game.goal == "" or k.state == Karvon.State.TOWN:
		return
	var line: PackedVector2Array = k.world.map.roads[road].line
	var length: float = k.world.map.roads[road].length
	var near: float = Land.nearest(line, game.world.rider.place).along / length
	var ends: Array = k.world.map.roads[road].ends
	if game.goal == ends[0]:
		near = 1.0 - near
	var from: String = ends[0] if game.goal == ends[1] else ends[1]
	var left := 380.0 + game.safe.x
	var right := size.x - 410.0 - game.safe.y
	for i in _days + 1:
		var at := lerpf(left, right, float(i) / _days)
		var knot := Kit.icon_texture("tugun_bor" if float(i) / _days <= near + 0.02 else "tugun_yoq")
		_rope.draw_texture(knot, Vector2(at, 22) - knot.get_size() / 2.0)
	var font := Kit.theme().default_font
	var spot := Vector2(lerpf(left, right, clampf(near, 0.0, 1.0)), 14)
	for side: Array in [[from, left], [game.goal, right]]:
		var name := game.place_name(side[0])
		var wide := font.get_string_size(name, HORIZONTAL_ALIGNMENT_LEFT, -1, 22).x
		var y := 100.0 if absf(side[1] - spot.x) < 50.0 + wide / 2.0 else 46.0 # below the camel's flag
		_rope.draw_style_box(Kit.theme().get_stylebox("panel", "Yorliq"), Rect2(side[1] - wide / 2.0 - 14, y, wide + 28, 36))
		_rope.draw_string(font, Vector2(side[1] - wide / 2.0, y + 26), name, HORIZONTAL_ALIGNMENT_LEFT, -1, 22, Kit.LIGHT)
	var flag := Kit.icon_texture("osma_sariq")
	_rope.draw_texture(flag, spot - Vector2(flag.get_width() / 2.0, 0))
	_rope.draw_texture_rect(Kit.icon_texture("tuya_qora"), Rect2(spot + Vector2(-30, 12), Vector2(60, 60)), false)


func _flag(picture: String, corner: Control.LayoutPreset, offset: Vector2) -> TextureRect:
	var f := TextureRect.new()
	f.texture = Kit.icon_texture(picture)
	f.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(f)
	f.set_anchors_and_offsets_preset(corner)
	f.position += offset
	return f


func _under(node: Control, y: float) -> Label:
	var l := Kit.label("", "Izoh", HORIZONTAL_ALIGNMENT_CENTER)
	node.add_child(l)
	l.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	l.position.y = y
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


func _diamond(shape: String, offset: Vector2, picture: String, text: String, big: float, press: Callable) -> TextureButton:
	var b := TextureButton.new()
	b.texture_normal = Kit.icon_texture(shape + "_oddiy")
	b.texture_pressed = Kit.icon_texture(shape + "_bosilgan")
	b.texture_disabled = Kit.icon_texture(shape + "_ochiq_emas")
	b.focus_mode = Control.FOCUS_NONE
	b.pressed.connect(func() -> void: Sound.play("interfeys/ui_charm", 0.8))
	b.pressed.connect(press)
	add_child(b)
	b.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	b.position += offset + b.texture_normal.get_size() - Vector2(game.safe.y, 0)
	var middle := b.texture_normal.get_size() / 2.0
	var face := Kit.icon(picture, big)
	b.add_child(face)
	face.position = middle - Vector2(big / 2.0, big / 2.0 + 14)
	face.size = Vector2(big, big)
	var l := Kit.label(text, "Izoh", HORIZONTAL_ALIGNMENT_CENTER)
	b.add_child(l)
	l.position = Vector2(0, middle.y + big / 2.0 - 18)
	l.size.x = middle.x * 2.0
	return b
