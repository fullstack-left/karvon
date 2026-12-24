class_name Kit
extends RefCounted
## Pieces every window is made of, in the look of assets/ui (felt and rope).
## A window asks for "a red button with a camel" and knows nothing of pictures.

const LIGHT := Color("#EFEFEB")
const DARK := Color("#251A2B")
const RED := Color("#A8242F")
const YELLOW := Color("#F0B43A")
const BLUE := Color("#26396F")
const PURPLE := Color("#3A2446")
const GREEN := Color("#14706B")
const GREY := Color("#8D8490")
const SAND := Color("#E7DAC0")

static var _theme: Theme


static func theme() -> Theme:
	if _theme == null:
		_theme = load("res://assets/ui/karvon_mavzu.tres")
	return _theme


## `kind`: Sarlavha, Nom, Raqam, RaqamKatta, Izoh (each also with Qora), Foyda, Zarar, MatnQora
static func label(text: String, kind := "", align := HORIZONTAL_ALIGNMENT_LEFT) -> Label:
	var l := Label.new()
	l.text = Loc.letters(text)
	l.theme_type_variation = kind
	l.horizontal_alignment = align
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	return l


## Makes the letters smaller until the longest line is no wider than this: other
## languages need more room than Uzbek. For a Label or a Button without a picture.
static func fit(piece: Control, wide: float) -> Control:
	var kind := piece.theme_type_variation
	var font := theme().get_font("font", kind)
	var size := piece.get_theme_font_size("font_size") if piece.has_theme_font_size_override("font_size") else theme().get_font_size("font_size", kind)
	while size > 14 and font.get_multiline_string_size(piece.get("text"), HORIZONTAL_ALIGNMENT_LEFT, -1, size).x > wide:
		size -= 1
	piece.add_theme_font_size_override("font_size", size)
	return piece


## Text that breaks into lines.
static func para(text: String, kind := "", width := 0.0) -> Label:
	var l := label(text, kind)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = width
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return l


## `kind`: "" red, TugmaSariq, TugmaNil, TugmaYashil, TugmaKul, KatakNil...
static func button(text: String, kind: String, press: Callable, picture := "", height := 76.0) -> Button:
	var b := Button.new()
	b.text = Loc.letters(text)
	b.theme_type_variation = kind
	b.custom_minimum_size = Vector2(76, height)
	b.focus_mode = Control.FOCUS_NONE
	if picture != "":
		b.icon = icon_texture(picture)
	b.pressed.connect(func() -> void: Sound.play("interfeys/ui_yogoch_orqaga" if picture == "ortga_oq" else "interfeys/ui_yogoch", 0.7))
	if press.is_valid():
		b.pressed.connect(press)
	return b


## A flat sign; what has none (the newer goods) is shown by its picture.
static func icon_texture(name: String) -> Texture2D:
	if theme().has_icon(name, "Karvon"):
		return theme().get_icon(name, "Karvon")
	return load("res://assets/ui/rasm/%s.png" % name.trim_suffix("_oq").trim_suffix("_qora"))


static func icon(name: String, size := 48.0) -> TextureRect:
	var r := TextureRect.new()
	r.texture = icon_texture(name)
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	r.custom_minimum_size = Vector2(size, size)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return r


## A painted picture of a thing itself: goods, animals, men (assets/ui/rasm).
static func picture(name: String, size := 96.0) -> TextureRect:
	var r := icon("tanga_oq", size)
	r.texture = load("res://assets/ui/rasm/%s.png" % name)
	r.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	return r


## A picture with a number beside it.
static func count(name: String, text: String, kind := "Nom", size := 54.0) -> HBoxContainer:
	return row([picture(name, size), label(text, kind)], 6, BoxContainer.ALIGNMENT_CENTER)


## A light pocket in the felt where a picture lies. Empty ones are only a trace.
static func pocket(empty := false) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = Color(SAND, 0.13) if empty else SAND
	s.border_color = Color(SAND, 0.3) if empty else SAND.darkened(0.22)
	s.set_border_width_all(3)
	s.set_corner_radius_all(16)
	s.set_content_margin_all(6)
	return s


## A button that is such a pocket, with `inside` on it.
static func cell(inside: Control, press: Callable, empty := false) -> Button:
	var b := button("", "TugmaKul", press)
	for state: String in ["normal", "hover", "pressed", "disabled", "hover_pressed"]:
		var s := pocket(empty)
		if state == "pressed":
			s.bg_color = s.bg_color.darkened(0.12)
		b.add_theme_stylebox_override(state, s)
	inside.set_anchors_preset(Control.PRESET_FULL_RECT)
	mute(inside)
	b.add_child(inside)
	return b


## Settings and the way out: three strands of rope.
static func three_lines(press: Callable) -> Button:
	var b := button("", "TugmaNil", press, "", 62)
	b.custom_minimum_size.x = 66
	b.draw.connect(func() -> void:
		for i in 3:
			b.draw_line(Vector2(19, 19 + i * 11), Vector2(47, 19 + i * 11), LIGHT, 5.0))
	return b


## A felt tag in the upper right corner of `on`.
static func mark(on: Control, text: String, size := 24, left := false) -> void:
	var m := panel("Yorliq", small(label(text, "Nom", HORIZONTAL_ALIGNMENT_CENTER), size))
	m.custom_minimum_size = Vector2(42, 40)
	on.add_child(m)
	mute(m)
	m.set_anchors_and_offsets_preset(Control.PRESET_TOP_LEFT if left else Control.PRESET_TOP_RIGHT)
	m.grow_horizontal = Control.GROW_DIRECTION_END if left else Control.GROW_DIRECTION_BEGIN
	m.position.y = -6


## The mouse goes through `node` and everything on it.
static func mute(node: Control) -> void:
	node.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for child in node.get_children():
		if child is Control:
			mute(child)


## Another size of letters for a label or a button.
static func small(node: Control, size: int) -> Control:
	node.add_theme_font_size_override("font_size", size)
	return node


static func panel(kind: String, child: Control = null) -> PanelContainer:
	var p := PanelContainer.new()
	p.theme_type_variation = kind
	if child:
		p.add_child(child)
	return p


static func row(children: Array, gap := 12, align := BoxContainer.ALIGNMENT_BEGIN) -> HBoxContainer:
	return _box(HBoxContainer.new(), children, gap, align)


static func column(children: Array, gap := 10, align := BoxContainer.ALIGNMENT_BEGIN) -> VBoxContainer:
	return _box(VBoxContainer.new(), children, gap, align)


static func space(least := 0.0) -> Control:
	var c := Control.new()
	c.custom_minimum_size = Vector2(least, least)
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	c.size_flags_vertical = Control.SIZE_EXPAND_FILL
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return c


static func wide(node: Control, share := 1.0) -> Control:
	node.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	node.size_flags_stretch_ratio = share
	return node


static func tall(node: Control, share := 1.0) -> Control:
	node.size_flags_vertical = Control.SIZE_EXPAND_FILL
	node.size_flags_stretch_ratio = share
	return node


static func scroll(child: Control) -> ScrollContainer:
	var s := ScrollContainer.new()
	s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	child.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	s.add_child(child)
	return tall(wide(s))


static func margins(child: Control, left: float, top: float, right: float, bottom: float) -> MarginContainer:
	var m := MarginContainer.new()
	for side: Array in [["left", left], ["top", top], ["right", right], ["bottom", bottom]]:
		m.add_theme_constant_override("margin_" + side[0], int(side[1]))
	m.add_child(child)
	return m


## An icon with a number, for the bar at the top.
static func tag(picture: String, text: String, kind := "Nom") -> HBoxContainer:
	return row([icon(picture, 46), label(text, kind)], 8, BoxContainer.ALIGNMENT_CENTER)


static func clear(node: Node) -> void:
	for child in node.get_children():
		node.remove_child(child)
		child.queue_free()


static func _box(box: BoxContainer, children: Array, gap: int, align: BoxContainer.AlignmentMode) -> BoxContainer:
	box.add_theme_constant_override("separation", gap)
	box.alignment = align
	for child: Variant in children:
		if child != null:
			box.add_child(child)
	return box
