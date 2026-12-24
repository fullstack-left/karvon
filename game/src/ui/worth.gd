class_name Worth
extends Control
## What everything is worth, from gate to gate: a line that climbs, a knot for
## every town, and the last number beside it.

var points: Array = [] # [[day, worth], ...]


func _init(list: Array) -> void:
	points = list
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	custom_minimum_size = Vector2(400, 230)


func _draw() -> void:
	var font: Font = Kit.theme().default_font
	var values: Array = points.map(func(p: Array) -> int: return p[1])
	var low := float(values.min())
	var high := float(values.max())
	var air := maxf((high - low) * 0.12, 60.0)
	low = maxf(low - air, 0.0)
	high += air
	var box := Rect2(10, 10, size.x - 110, size.y - 42)
	var first: int = points[0][0]
	var days := maxi(points[-1][0] - first, 1)
	var line := PackedVector2Array()
	for p: Array in points:
		line.append(Vector2(box.position.x + box.size.x * (p[0] - first) / days, box.end.y - box.size.y * (p[1] - low) / (high - low)))
	for i in 4:
		var y := box.position.y + box.size.y * i / 3.0
		draw_line(Vector2(box.position.x, y), Vector2(box.end.x, y), Color(Kit.DARK, 0.10), 2.0)
	var c := Trend.UP if values[-1] >= values[0] else Trend.DOWN
	if line.size() > 1 and line[-1].x - line[0].x > 1.0:
		var under := line.duplicate()
		under.append(Vector2(line[-1].x, box.end.y))
		under.append(Vector2(line[0].x, box.end.y))
		for i in line.size() - 1: # piece by piece: two gates on one day would break a single shape
			if line[i + 1].x - line[i].x > 0.5:
				draw_colored_polygon(PackedVector2Array([line[i], line[i + 1], Vector2(line[i + 1].x, box.end.y), Vector2(line[i].x, box.end.y)]), Color(c, 0.16))
		draw_polyline(line, c, 4.0, true)
	for i in line.size():
		draw_circle(line[i], 6.0, c)
		draw_circle(line[i], 2.6, Color.WHITE)
	var last := line[-1]
	draw_string(Kit.theme().get_font("font", "Nom"), Vector2(last.x + 12, clampf(last.y + 8, 24.0, box.end.y)), Loc.number(values[-1]), HORIZONTAL_ALIGNMENT_LEFT, -1, 24, c)
	draw_string(font, Vector2(box.position.x, size.y - 8), Loc.t("kun", {"n": first}), HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Color(Kit.DARK, 0.7))
	var now := Loc.t("kun", {"n": points[-1][0]})
	draw_string(font, Vector2(box.end.x - font.get_string_size(now, HORIZONTAL_ALIGNMENT_LEFT, -1, 18).x, size.y - 8), now, HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Color(Kit.DARK, 0.7))
