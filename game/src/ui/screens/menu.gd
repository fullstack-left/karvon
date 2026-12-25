class_name MenuScreen
extends Screen
## The first thing one sees: the Seven Bandits light up one by one and turn
## out to be a camel. Under it the real one stands by the fire. Below, leather tags on the caravan rope.

const TAGS := "res://assets/brend/yorliq_%s.png"

var _time := 0.0
var _tags: Array[Control] = []
var _fire := Fire.new()


func _ready() -> void:
	super()
	Sound.play("tovush/qongiroq_katta_1", 0.5)
	game.world.heaven.show_figure(0.0)
	_fire.position = game.world.ground.spot(Game.MENU_PLACE + Vector2(1.55, -1.55))
	game.world.add_child(_fire)


func _build() -> void:
	_tags.clear()
	var word := TextureRect.new()
	word.texture = load("res://assets/brend/soz-oq.svg")
	word.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	word.position = Vector2(44 + game.safe.x, 38)
	word.size = Vector2(392, 70)
	word.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(word)
	var under := Kit.label(Loc.t("menyu.kichik"), "Nom")
	under.add_theme_font_size_override("font_size", 28)
	under.position = Vector2(46 + game.safe.x, 112)
	add_child(under)
	var version := Kit.label(str(ProjectSettings.get_setting("application/config/version")), "Izoh")
	version.modulate.a = 0.7
	add_child(version)
	version.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	version.position += Vector2(-30 - game.safe.y, 24)

	var tongues := Kit.row([], 8)
	for name: String in Loc.NAMES:
		var b := Kit.small(Kit.button("", "TugmaKul", func() -> void: Options.choose_language(game, name), "", 64), 22) as Button
		b.text = {"uz": "Oʻz", "ru": "Рус", "en": "Eng"}[name]
		b.toggle_mode = true
		b.set_pressed_no_signal(Loc.language == name)
		tongues.add_child(b)
	add_child(tongues)
	tongues.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	tongues.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	tongues.position += Vector2(-30 - game.safe.y, 60)

	var rope := Control.new()
	rope.mouse_filter = Control.MOUSE_FILTER_IGNORE
	rope.set_anchors_preset(Control.PRESET_FULL_RECT)
	rope.draw.connect(_draw_rope.bind(rope))
	add_child(rope)
	var saved := Save.read(game.data)
	if saved.is_empty():
		_tag("davom", Loc.t("menyu.yangi"), Loc.t("menyu.birinchi"), func() -> void: game.begin_story())
	else:
		var j: Karvon = saved.k
		var where: String = game.place_name(j.city) if j.state == Karvon.State.TOWN else Loc.t("menyu.yolda")
		_tag("davom", Loc.t("menyu.davom"), Loc.t("menyu.saqlangan", {"joy": where, "kun": j.day, "n": Loc.number(j.money)}), func() -> void: game.load_game())
		_tag("yangi", Loc.t("menyu.yangi"), "", _new)
	if Save.exists(Save.SUHO):
		_tag("yangi", Loc.t("menyu.suho"), Loc.t("menyu.suho_izoh"), func() -> void:
			game.open(ConfirmScreen.new(game, Loc.t("menyu.suho_savol"), Loc.t("menyu.davom"), game.load_game.bind(Save.SUHO), Loc.t("menyu.boshidan"), Band.start.bind(game))))
	else:
		_tag("yangi", Loc.t("menyu.suho"), Loc.t("menyu.suho_izoh"), func() -> void: Band.start(game))
	_tag("yangi", Loc.t("menyu.birga"), Loc.t("menyu.birga_izoh"), func() -> void:
		game._drop_windows() # the sky over the menu goes with it
		game.open(PartyScreen.new(game)))
	_tag("sozlama", Loc.t("sozlama.nom"), "", func() -> void: game.open(OptionsScreen.new(game)))
	_hang()
	resized.connect(_hang)


func _tag(shape: String, text: String, line: String, press: Callable) -> void:
	var b := Button.new()
	var big := shape == "davom"
	for state: Array in [["normal", ""], ["hover", ""], ["pressed", "_bosilgan"], ["hover_pressed", "_bosilgan"]]:
		var skin := StyleBoxTexture.new()
		skin.texture = load(TAGS % (shape + state[1]))
		b.add_theme_stylebox_override(state[0], skin)
	b.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	b.focus_mode = Control.FOCUS_NONE
	b.size = load(TAGS % shape).get_size() / 2.0
	b.pivot_offset = Vector2(b.size.x / 2.0, 14)
	b.pressed.connect(func() -> void: Sound.play("interfeys/ui_charm"))
	b.pressed.connect(press)
	var words: Array = [Kit.label(text, "SarlavhaQora" if big else "Nom", HORIZONTAL_ALIGNMENT_LEFT if big else HORIZONTAL_ALIGNMENT_CENTER)]
	words[0].add_theme_font_size_override("font_size", 40 if big else 27)
	if line != "":
		words.append(Kit.label(line, "IzohQora" if big else "Izoh", HORIZONTAL_ALIGNMENT_LEFT if big else HORIZONTAL_ALIGNMENT_CENTER))
	var inside := Kit.margins(Kit.column(words, -6, BoxContainer.ALIGNMENT_CENTER), 26 if big else 8, 26, 20 if big else 8, 6)
	inside.set_anchors_preset(Control.PRESET_FULL_RECT)
	inside.mouse_filter = Control.MOUSE_FILTER_IGNORE
	inside.get_child(0).mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(inside)
	add_child(b)
	_tags.append(b)


func _hang() -> void:
	var x := 40.0 + game.safe.x
	var wide := 0.0
	for t in _tags:
		wide += t.size.x
	# Five of them on a narrow screen hang closer, and a little smaller if they must
	var gap := clampf((size.x - x - 30.0 - game.safe.y - wide) / maxf(1.0, _tags.size() - 1), 8.0, 22.0)
	var small := minf(1.0, (size.x - x - 30.0 - game.safe.y - gap * (_tags.size() - 1)) / wide)
	for t in _tags:
		t.scale = Vector2.ONE * small
		t.position = Vector2(x - t.pivot_offset.x * (1.0 - small), _rope_at(x + t.size.x * small / 2.0) - 4.0)
		x += t.size.x * small + gap


func _rope_at(x: float) -> float:
	var half := size.x / 2.0
	return size.y - 172.0 + 16.0 * (1.0 - pow((x - half) / half, 2)) + 1.5 * sin(_time * 0.9 + x * 0.004)


func _draw_rope(rope: Control) -> void:
	var line := PackedVector2Array()
	for i in 41:
		var x := size.x * i / 40.0
		line.append(Vector2(x, _rope_at(x)))
	rope.draw_polyline(line, Color("#120D17"), 13, true)
	var x := -8.0
	var i := 0
	while x < size.x + 8.0:
		var y := _rope_at(x)
		rope.draw_line(Vector2(x - 4, y + 4), Vector2(x + 4, y - 4), [Kit.LIGHT, Kit.RED, Kit.LIGHT, Color("#3B2A35")][i % 4], 5.0, true)
		x += 6.4
		i += 1


func _process(delta: float) -> void:
	if not self in game.windows: # a journey has begun in this very frame, the clock is its own now
		return
	_time += delta
	# the camel is drawn in two seconds, then fades a little
	game.world.heaven.show_figure(smoothstep(0.7, 2.2, _time) * lerpf(1.0, 0.72, smoothstep(4.0, 9.0, _time)))
	game.world.clock.time = 90.3 + minf(_time * 0.01, 6.0)
	for i in _tags.size():
		var t := _tags[i]
		var fall := smoothstep(0.3 + i * 0.15, 0.9 + i * 0.15, _time)
		t.position.y = _rope_at(t.position.x + t.size.x / 2.0) - 4.0 + (1.0 - fall) * 220.0 + (8.0 if (t as Button).button_pressed else 0.0)
		t.rotation = 0.05 * sin(_time * 3.0 + i) * exp(-maxf(_time - 0.6, 0.0) * 1.2) + 0.006 * sin(_time * 0.9 + i * 1.7)
	get_child(3).queue_redraw()


func _exit_tree() -> void:
	_fire.queue_free()
	game.world.heaven.show_figure(0.0)


func _new() -> void:
	game.open(ConfirmScreen.new(game, Loc.t("menyu.ishonch"), Loc.t("menyu.yangi"), func() -> void: game.begin_story()))


func back() -> void:
	game.get_tree().quit()
