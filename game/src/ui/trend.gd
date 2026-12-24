class_name Trend
extends Control
## Prices the way traders read them: a green arrow up, a red arrow down and
## how many percent; and the line of the last days.

const UP := Color("#1F9D55")
const DOWN := Color("#D3323C")
const EVEN := 0.008 # smaller changes are none

var days: Array = [] # prices, today's last
var usual := 0.0


## Arrow and percent. `on_dark`: brighter colours for dark felt.
static func tag(change: float, size := 20, on_dark := false) -> HBoxContainer:
	var arrow := Control.new()
	arrow.custom_minimum_size = Vector2(size * 0.8, size)
	arrow.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	arrow.draw.connect(func() -> void: draw_arrow(arrow, Rect2(Vector2.ZERO, arrow.size), change, on_dark))
	var words := "%d%%" % roundi(absf(change) * 100.0)
	var l := Kit.small(Kit.label(words, "Nom"), size) as Label
	l.add_theme_color_override("font_color", color(change, on_dark))
	return Kit.row([arrow, l], 4, BoxContainer.ALIGNMENT_CENTER)


static func color(change: float, on_dark := false) -> Color:
	if absf(change) < EVEN:
		return Color("#B9AFC0") if on_dark else Kit.GREY
	var c := UP if change > 0.0 else DOWN
	return c.lightened(0.28) if on_dark else c


static func draw_arrow(on: CanvasItem, box: Rect2, change: float, on_dark := false) -> void:
	var c := box.get_center()
	var r := minf(box.size.x, box.size.y) * 0.5
	if absf(change) < EVEN:
		on.draw_line(c - Vector2(r * 0.8, 0), c + Vector2(r * 0.8, 0), color(change, on_dark), 3.0)
		return
	var up := -1.0 if change > 0.0 else 1.0
	on.draw_colored_polygon(PackedVector2Array([c + Vector2(0, up * r), c + Vector2(-r, -up * r * 0.75), c + Vector2(r, -up * r * 0.75)]), color(change, on_dark))


func _init(prices: Array, normal: float) -> void:
	days = prices
	usual = normal
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	custom_minimum_size = Vector2(300, 170)


func _draw() -> void:
	var font: Font = Kit.theme().default_font
	var low: float = minf(days.min(), usual)
	var high: float = maxf(days.max(), usual)
	var air := maxf((high - low) * 0.18, usual * 0.04)
	low -= air
	high += air
	var box := Rect2(8, 8, size.x - 74, size.y - 36)
	var spot := func(i: int, price: float) -> Vector2:
		return Vector2(box.position.x + box.size.x * i / maxf(days.size() - 1, 1.0), box.end.y - box.size.y * (price - low) / (high - low))
	for i in 4:
		var y := box.position.y + box.size.y * i / 3.0
		draw_line(Vector2(box.position.x, y), Vector2(box.end.x, y), Color(Kit.DARK, 0.10), 2.0)
	var y0: float = spot.call(0, usual).y
	draw_dashed_line(Vector2(box.position.x, y0), Vector2(box.end.x, y0), Color(Kit.DARK, 0.55), 2.0, 9.0)
	var now: float = days[-1]
	var c := color(now / usual - 1.0)
	var line := PackedVector2Array()
	for i in days.size():
		line.append(spot.call(i, days[i]))
	var under := line.duplicate()
	under.append(Vector2(box.end.x, box.end.y))
	under.append(Vector2(box.position.x, box.end.y))
	draw_colored_polygon(under, Color(c, 0.16))
	draw_polyline(line, c, 4.0, true)
	draw_circle(line[-1], 8.0, c)
	draw_circle(line[-1], 3.5, Color.WHITE)
	# Today's price and the usual one stand at the right, never on each other
	var here: float = clampf(line[-1].y, box.position.y + 8.0, box.end.y - 4.0)
	draw_string(Kit.theme().get_font("font", "Nom"), Vector2(box.end.x + 14, here + 8), str(roundi(now)), HORIZONTAL_ALIGNMENT_LEFT, -1, 23, c)
	if absf(y0 - here) > 24.0:
		draw_string(font, Vector2(box.end.x + 14, y0 + 6), str(roundi(usual)), HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Color(Kit.DARK, 0.7))
	draw_string(font, Vector2(box.position.x, size.y - 6), Loc.t("bozor.kun_oldin", {"n": days.size() - 1}), HORIZONTAL_ALIGNMENT_LEFT, -1, 17, Color(Kit.DARK, 0.7))
	var today := Loc.t("bozor.bugun")
	draw_string(font, Vector2(box.end.x - font.get_string_size(today, HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x, size.y - 6), today, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, Color(Kit.DARK, 0.7))
