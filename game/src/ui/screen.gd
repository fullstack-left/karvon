class_name Screen
extends Control
## A window over the world. It shows what `game.k` knows, changes it only by
## calling the rules, and rebuilds itself after every change.

signal closed

var game: Game
var k: Karvon
var in_the_open := false # people act in the world behind it, no other window in between


func _init(owner_game: Game) -> void:
	game = owner_game
	k = game.k
	theme = Kit.theme()
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP


func _ready() -> void:
	refresh()


## Builds the window anew. Windows are small, so nothing is patched in place.
func refresh() -> void:
	Kit.clear(self)
	_build()


func _build() -> void:
	pass


func close() -> void:
	closed.emit()


## The Android back button and Esc.
func back() -> void:
	close()


## The frame most windows share: a red band with a title, and the content.
## `see_through`: the world behind is part of the picture.
func frame(title: String, content: Control, extra: Array = [], with_back := true, see_through := false, lit_back := false) -> void:
	var ground := ColorRect.new()
	ground.visible = not see_through
	ground.color = Color("#2C1A36")
	ground.set_anchors_preset(Control.PRESET_FULL_RECT)
	ground.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(ground)
	var bar: Array = []
	if with_back:
		var b := Kit.button("", "TugmaNil", back, "ortga_oq", 62)
		b.custom_minimum_size = Vector2(72, 62)
		bar.append(Nudge.light(b, lit_back))
	bar.append(Kit.label(title, "Sarlavha"))
	bar.append(Kit.space())
	bar.append_array(extra)
	var line := Kit.row(bar, 22)
	line.alignment = BoxContainer.ALIGNMENT_BEGIN
	var band := Kit.panel("Tasma", Kit.margins(line, game.safe.x, 0, game.safe.y, 0))
	band.custom_minimum_size.y = 100
	var body := Kit.tall(Kit.margins(content, 20 + game.safe.x, 4, 20 + game.safe.y, 16))
	var all := Kit.column([band, body], 0)
	all.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(all)


## A small window in the middle, the world or the last window dimmed behind it.
func popup(title: String, picture: String, under: String, content: Control, wide := 860.0) -> void:
	var words := Kit.column([Kit.label(title, "SarlavhaQora"), Kit.label(under, "IzohQora")], -6, BoxContainer.ALIGNMENT_CENTER)
	var pocket := PanelContainer.new()
	pocket.add_theme_stylebox_override("panel", Kit.pocket())
	pocket.add_child(Kit.picture(picture, 96))
	var paper := Kit.panel("PanelOq", Kit.column([Kit.row([pocket, Kit.wide(words), closer()], 18), content], 10))
	paper.custom_minimum_size.x = wide
	centred(paper, 0.6)


## `node` in the middle of the screen, what is behind darkened by `dim`.
func centred(node: Control, dim := 0.0) -> void:
	if dim > 0.0:
		var shade := ColorRect.new()
		shade.color = Color(Kit.DARK, dim)
		shade.set_anchors_preset(Control.PRESET_FULL_RECT)
		shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(shade)
	var middle := CenterContainer.new()
	middle.set_anchors_preset(Control.PRESET_FULL_RECT)
	middle.mouse_filter = Control.MOUSE_FILTER_IGNORE
	middle.add_child(node)
	add_child(middle)


## The red cross in the corner.
func closer() -> Button:
	var b := Kit.button("", "", back, "yopish_oq", 62)
	b.custom_minimum_size = Vector2(66, 62)
	b.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	b.add_theme_constant_override("icon_max_width", 34)
	b.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	return b


## Money, load and day: what one looks at before every decision.
func purse() -> Array:
	return [
		Kit.label(Loc.t("kun", {"n": k.day})),
		Kit.tag("tuya_oq", "%d / %d" % [k.load_weight(), k.capacity()]),
		Kit.tag("tanga_oq", Loc.number(k.money)),
	]
