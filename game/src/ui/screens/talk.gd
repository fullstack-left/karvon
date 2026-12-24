class_name TalkScreen
extends Screen
## People speaking, and the choice at the end. Used for every scene: quests,
## events, bandits, the toll post, the ferry.
##   lines: [{who, text}], who "" is the narrator
##   choices: [{text, hint, open, kind}]
##   changes: from Tally, shown with the last line

signal chosen(index: int)

const LETTERS := 55.0 # per second

var title := ""
var lines: Array = []
var choices: Array = []
var changes: Array = []
var seconds := 0.0 # time to choose, 0 is for ever; running out chooses -1
var at := 0
var _shown := 0.0
var _text: Label
var _bar: ProgressBar
var _left := 0.0


func _init(owner_game: Game, head: String, said: Array, options: Array, result: Array = [], time := 0.0) -> void:
	super(owner_game)
	in_the_open = true
	title = head
	lines = said
	choices = options
	changes = result
	seconds = time
	_left = time


func _build() -> void:
	var line: Dictionary = lines[at] if at < lines.size() else {"who": "", "text": ""}
	game.world.stage.speak(line.who, game.model(line.who))
	var shade := ColorRect.new()
	shade.color = Color(0.09, 0.05, 0.12, 0.0 if game.world.stage.open else 0.45)
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	shade.gui_input.connect(_tapped)
	add_child(shade)
	var last := at >= lines.size() - 1
	var who: Dictionary = game.talk.people.get(line.who, {"name": "", "role": ""})
	var body: Array = []
	if line.who != "":
		body.append(Kit.row([Kit.label(who.name, "NomQora"), Kit.label(who.role, "IzohQora")], 16))
	elif title != "":
		body.append(Kit.label(title, "NomQora"))
	_text = Kit.para(line.text, "MatnQora")
	_text.add_theme_font_size_override("font_size", 28)
	_text.custom_minimum_size.y = 76
	_text.vertical_alignment = VERTICAL_ALIGNMENT_TOP
	_text.visible_characters = int(_shown) if _shown < _text.text.length() else -1
	body.append(_text)
	if last and not changes.is_empty():
		body.append(_change_row())
	if last and seconds > 0.0:
		_bar = ProgressBar.new()
		_bar.show_percentage = false
		_bar.max_value = seconds
		_bar.value = _left
		_bar.custom_minimum_size.y = 14
		body.append(_bar)
	if last and not choices.is_empty():
		body.append(_buttons())
	else:
		body.append(Kit.row([Kit.space(), Kit.label("%d / %d" % [at + 1, lines.size()], "IzohQora"),
				Kit.button(Loc.t("davom"), "TugmaKul", _next, "", 58)], 16))
	var paper := Kit.panel("PanelOq", Kit.column(body, 10))
	paper.gui_input.connect(_tapped)
	var hold := Kit.margins(Kit.column([Kit.space(), paper], 0), 70 + game.safe.x, 20, 70 + game.safe.y, 18)
	hold.set_anchors_preset(Control.PRESET_FULL_RECT)
	hold.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hold.get_child(0).mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(hold)


func _buttons() -> Control:
	var grid := GridContainer.new()
	grid.columns = 1 if choices.size() == 1 else 2
	grid.add_theme_constant_override("h_separation", 14)
	grid.add_theme_constant_override("v_separation", 6)
	for i in choices.size():
		var c: Dictionary = choices[i]
		var b := Kit.button(c.text, c.get("kind", "TugmaNil"), _choose.bind(i), c.get("picture", ""), 66)
		b.add_theme_font_size_override("font_size", 28 if c.text.length() < 24 else 24)
		b.disabled = not c.get("open", true)
		b.clip_text = false
		var cell: Array = [b]
		if c.get("hint", "") != "":
			var hint := Kit.para(c.hint, "IzohQora")
			hint.add_theme_font_size_override("font_size", 20)
			hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			cell.append(hint)
		grid.add_child(Kit.wide(Kit.column(cell, 0)))
	return grid


func _change_row() -> Control:
	var flow := HFlowContainer.new()
	flow.add_theme_constant_override("h_separation", 26)
	for c: Dictionary in changes:
		var l := Kit.label(c.text, "MatnQora")
		l.add_theme_color_override("font_color", Kit.GREEN if c.good else Kit.RED)
		l.add_theme_font_size_override("font_size", 26)
		flow.add_child(Kit.row([Kit.icon(c.picture + "_qora", 40), l], 8))
	return flow


func _process(delta: float) -> void:
	if _text and _text.visible_characters >= 0:
		_shown += delta * LETTERS
		_text.visible_characters = int(_shown) if _shown < _text.text.length() else -1
	if seconds > 0.0 and at >= lines.size() - 1:
		_left -= delta
		if _bar:
			_bar.value = _left
		if _left <= 0.0:
			_choose(-1)


func _tapped(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		if _text.visible_characters >= 0:
			_shown = 1e6
		elif at < lines.size() - 1 or choices.is_empty():
			_next()


func _next() -> void:
	if at < lines.size() - 1:
		at += 1
		_shown = 0.0
		refresh()
	elif choices.is_empty():
		_choose(0)


func _choose(i: int) -> void:
	set_process(false)
	chosen.emit(i)


func back() -> void:
	_next()
