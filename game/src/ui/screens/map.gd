class_name MapScreen
extends Screen
## The map, sewn in felt: one stitch of a road is one day. In a town it is
## where the next road is chosen; on the way it only shows where one is.

var road := ""
var sheet: Sheet
var _moving := false


func _init(owner_game: Game) -> void:
	super(owner_game)
	var roads := Road.options(k)
	if k.state == Karvon.State.TOWN and not roads.is_empty():
		road = roads[0]
		for r in roads: # the road the story or an order asks for comes first
			var to := Road.other_end(k, r)
			if k.orders.get(to, {}).get("promised", false) or k.freight.get("to", "") == to:
				road = r


func _build() -> void:
	var old := sheet
	sheet = Sheet.new(game)
	sheet.road = road
	if old:
		sheet.zoom = old.zoom
		sheet.middle = old.middle
	sheet.set_anchors_preset(Control.PRESET_FULL_RECT)
	var felt := TextureRect.new()
	felt.texture = load("res://assets/ui/naqsh/shox_royan.res")
	felt.stretch_mode = TextureRect.STRETCH_TILE
	felt.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	felt.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(felt)
	add_child(sheet)
	sheet.right = 500.0 + game.safe.y
	var b := Kit.button("", "TugmaNil", back, "ortga_oq", 62)
	b.custom_minimum_size = Vector2(72, 62)
	b.position = Vector2(18 + game.safe.x, 14)
	b.disabled = _moving
	add_child(b)
	var side := Kit.column([], 8)
	if k.state == Karvon.State.TOWN:
		var list := Kit.column([], 6)
		for r: String in Road.options(k):
			list.add_child(_card(r))
		side.add_child(Kit.scroll(list))
		var buttons := Kit.row([], 8)
		if road != "" and trip_known(road):
			var send := Kit.button(Loc.t("xarita.yuborish"), "TugmaYashil", _send, "", 92)
			send.add_theme_font_size_override("font_size", 24)
			buttons.add_child(send)
		if road != "":
			side.add_child(_guide())
		var go := Kit.button(Loc.t("xarita.chiqish"), "TugmaSariq", func() -> void: game.ride_out(road), "tuya_qora", 92)
		go.disabled = road == ""
		buttons.add_child(Kit.wide(go))
		side.add_child(buttons)
	elif not _moving:
		side.add_child(Kit.space())
		side.add_child(Kit.panel("PanelOq", _here()))
	else:
		side.add_child(Kit.space())
		side.add_child(Kit.panel("PanelOq", Kit.column([Kit.label(Loc.t("kun", {"n": k.day}), "SarlavhaQora"), Kit.para(Loc.t("xarita.yolda", {"n": roundi(k.water)}), "MatnQora")], 4)))
	var hold := Kit.margins(side, 0, 14, 18 + game.safe.y, 14)
	add_child(hold)
	hold.set_anchors_and_offsets_preset(Control.PRESET_RIGHT_WIDE)
	hold.offset_left = -492 - game.safe.y


## A man who leads: the caravan follows him by itself and one only watches.
func _guide() -> Button:
	var price := Beasts.guide_price(k, road)
	var b := Kit.button(Loc.t("xarita.yolboshchi_tekin") if price == 0 else Loc.t("xarita.yolboshchi", {"n": price}), "TugmaNil", func() -> void:
		if Beasts.hire_guide(k, road):
			game.ride_out(road), "", 76)
	b.icon = load("res://assets/ui/rasm/yolboshchi.png")
	b.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	b.add_theme_constant_override("icon_max_width", 60)
	b.disabled = k.money < price
	return Kit.small(b, 26)


func trip_known(r: String) -> bool:
	return game.trip.knows(r)


func _card(r: String) -> Control:
	var p := Road.preview(k, r)
	var chosen := r == road
	var dark := "Qora" if chosen else ""
	var ink := "_qora" if chosen else "_oq"
	var facts := Kit.row([], 18)
	for f: Array in [["kun", p.days, "xarita.kun"], ["tanga", Loc.number(p.cost + p.toll), "xarita.tanga"], ["xavf", "%d%%" % p.risk, "xarita.xavf"]]:
		var n := Kit.label(str(f[1]), "Nom" + dark)
		if f[0] == "xavf" and p.risk >= 25:
			n.add_theme_color_override("font_color", Kit.RED if chosen else Kit.YELLOW)
		facts.add_child(Kit.wide(Kit.row([Kit.icon(f[0] + ink, 44), Kit.column([n, Kit.label(Loc.t(f[2]), "Izoh" + dark)], -10)], 8)))
	var body: Array = [Kit.label(k.world.map.roads[r].name, "Nom" + dark), facts]
	if chosen:
		body.append(Kit.para(_advice(r, p), "IzohQora"))
	var card := Kit.panel("PanelOq" if chosen else "PanelNil", Kit.column(body, 4))
	card.gui_input.connect(func(event: InputEvent) -> void:
		if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT and road != r:
			road = r
			refresh())
	card.mouse_filter = Control.MOUSE_FILTER_PASS
	return card


## What one would say to a friend who takes this road.
func _advice(r: String, p: Dictionary) -> String:
	var said: Array[String] = [Loc.t("xarita.yetasan", {"shahar": game.place_name(p.to), "kun": k.day + p.days})]
	var o: Dictionary = k.orders.get(p.to, {})
	if not o.is_empty() and p.to in Deals.known_orders(k):
		said.append(Loc.t("xarita.ulgurasan" if k.day + p.days <= o.until else "xarita.kechikasan", {"n": o.units, "mol": k.world.goods[o.good].name.to_lower()}))
	if p.thirst > 0:
		said.append(Loc.t("xarita.suvsiz", {"n": p.thirst}))
	if p.toll > 0:
		said.append(Loc.t("xarita.tamga", {"n": Loc.number(p.toll)}))
	if p.risk >= 15:
		k.guards += 5
		var with_more: int = Road.preview(k, r).risk
		k.guards -= 5
		said.append(Loc.t("xarita.qoriqchi", {"n": k.guards, "ko'p": k.guards + 5, "p": with_more}))
	return " ".join(said)


func _here() -> Control:
	var zone := Land.zone(k.world.map, game.world.rider.place)
	return Kit.column([
		Kit.label(zone.name, "SarlavhaQora"),
		Kit.para(Loc.t("xarita.hozir", {"kun": k.day, "suv": roundi(k.water), "qum": Loc.t("xarita.suv_ketadi" if zone.get("dry", false) else "xarita.suv_bor")}), "MatnQora"),
		HSeparator.new(), Kit.para(Story.journal(k), "IzohQora"),
		Kit.button(Loc.t("davom"), "TugmaSariq", back, "tuya_qora", 84)], 8)


## The caravan goes by itself along a road the player has ridden before.
func _send() -> void:
	_moving = true
	game.goal = Road.other_end(k, road)
	game.later(func() -> void:
		var before := Tally.take(k)
		Road.depart(k, road)
		refresh()
		while k.state == Karvon.State.ROAD:
			var from: float = k.trip.gone
			var line: PackedVector2Array = k.trip.line
			var length: float = k.trip.length
			var out := Road.next_day(k)
			var to: float = k.trip.gone if k.trip.has("gone") else length
			await sheet.walk(line, from, to)
			refresh()
			for place: String in out.get("places", []):
				await game.tale.scenes(place)
			if out.has("attack") or out.has("event"):
				await game.settle()
			elif out.has("zone") and k.state == Karvon.State.ROAD:
				await game.tale.scenes(out.zone)
		_moving = false
		game._stand_in_square()
		await game.tale.report(before)
		game.save()
		game.back_to_town())


func back() -> void:
	if not _moving:
		close()


## The felt itself: draws the land, moves under one finger, grows under two.
class Sheet extends Control:
	var game: Game
	var map: Dictionary
	var road := ""
	var zoom := 0.0 # pixels per metre
	var middle := Vector2.ZERO
	var right := 500.0 # width covered by the cards
	var walker := Vector2.INF
	var _fingers := {}

	func _init(g: Game) -> void:
		game = g
		map = g.k.world.map
		clip_contents = true

	func _ready() -> void:
		if zoom == 0.0:
			var box := Rect2(map.places.buxoro.pos, Vector2.ZERO)
			for id: String in map.places:
				if int(map.places[id].region) <= int(game.k.flags.region):
					box = box.expand(map.places[id].pos)
			box = box.grow(190)
			var room := Vector2(get_viewport_rect().size.x - right, get_viewport_rect().size.y - 40)
			zoom = minf(room.x / box.size.x, room.y / box.size.y)
			middle = box.get_center()

	func at(pos: Vector2) -> Vector2:
		var p := (pos - middle) * zoom
		return Vector2((size.x - right) / 2.0 + p.x, size.y / 2.0 - p.y)

	func _gui_input(event: InputEvent) -> void:
		if event is InputEventScreenTouch:
			if event.pressed:
				_fingers[event.index] = event.position
			else:
				_fingers.erase(event.index)
		elif event is InputEventScreenDrag:
			if _fingers.size() >= 2 and _fingers.has(event.index):
				var other: Vector2 = _fingers[_fingers.keys().filter(func(f: int) -> bool: return f != event.index)[0]]
				_grow(clampf(other.distance_to(event.position) / maxf(1.0, other.distance_to(_fingers[event.index])), 0.8, 1.25))
			else:
				_pan(event.relative)
			_fingers[event.index] = event.position
		elif event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT and _fingers.is_empty():
			_pan(event.relative)
		elif event is InputEventMouseButton and event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			_grow(1.1 if event.button_index == MOUSE_BUTTON_WHEEL_UP else 0.9)

	func _pan(by: Vector2) -> void:
		middle += Vector2(-by.x, by.y) / zoom
		middle = middle.clamp(Vector2(map.edge[0], map.edge[1]), Vector2(map.edge[2], map.edge[3]))
		queue_redraw()

	func _grow(factor: float) -> void:
		zoom = clampf(zoom * factor, 0.13, 0.8)
		queue_redraw()

	func walk(line: PackedVector2Array, from: float, to: float) -> void:
		var tween := create_tween()
		tween.tween_method(func(gone: float) -> void:
			walker = Land.point(line, gone)
			queue_redraw(), from, maxf(from + 1.0, to), 0.75)
		await tween.finished

	func _draw() -> void:
		var region := int(game.k.flags.region)
		for id: String in map.rivers:
			_valley(map.rivers[id])
		for id: String in map.rivers:
			var line := _screen(_round(map.rivers[id]))
			var wide := 15.0 if id == "zarafshon" else 24.0
			draw_polyline(line, Kit.LIGHT, wide + 8, true)
			draw_polyline(line, Kit.BLUE, wide, true)
			_dashes(line, Color(Kit.LIGHT, 0.5), 3.0, 16.0, 14.0)
		for r: String in map.roads:
			if map.roads[r].ends.all(func(t: String) -> bool: return int(map.places[t].region) <= region):
				_road(map.roads[r].line, r == road)
		_beyond(region)
		for id: String in map.places:
			if game.k.places.has(id) or ("sh" in map.places[id].type and int(map.places[id].region) <= region):
				_place(id, map.places[id])
		var here := walker
		if here == Vector2.INF:
			here = map.places[game.k.city].pos if game.k.state == Karvon.State.TOWN else game.world.rider.place
		var flag := Kit.icon_texture("osma_sariq")
		var spot := at(here)
		draw_texture_rect(flag, Rect2(spot - Vector2(34, 74), Vector2(68, 66)), false)
		draw_texture_rect(Kit.icon_texture("tuya_qora"), Rect2(spot - Vector2(23, 68), Vector2(46, 46)), false)

	## Green land along the water, with a white seam.
	func _valley(line: PackedVector2Array) -> void:
		for shape: PackedVector2Array in Geometry2D.offset_polyline(_round(line), 170.0, Geometry2D.JOIN_ROUND, Geometry2D.END_ROUND):
			var p := _screen(shape)
			draw_colored_polygon(p, Kit.GREEN)
			p.append(p[0])
			draw_polyline(p, Kit.LIGHT, 5.0, true)
			_dashes(p, Kit.GREEN.darkened(0.3), 5.0, 2.0, 6.0)

	## White felt strip with a dark seam after every day.
	func _road(line: PackedVector2Array, chosen: bool) -> void:
		var p := _screen(line)
		draw_polyline(p, Kit.DARK, 17.0 if chosen else 12.0, true)
		draw_polyline(p, Kit.YELLOW if chosen else Kit.LIGHT, 11.0 if chosen else 6.0, true)
		var length := Land.length(line)
		var gone: float = map.speed
		while gone < length - 60.0:
			var a := at(Land.point(line, gone))
			var way := (at(Land.point(line, gone + 5.0)) - a).normalized().orthogonal() * (8.0 if chosen else 5.0)
			draw_line(a - way, a + way, Kit.DARK, 5.0)
			gone += map.speed

	## Lands of later chapters lie under the storm.
	func _beyond(region: int) -> void:
		if region >= 2:
			return
		var x := at(Vector2(-260, 0)).x
		if x <= 0.0:
			return
		draw_rect(Rect2(0, 0, x, size.y), Color(Kit.DARK, 0.82))
		_dashes(PackedVector2Array([Vector2(x, 0), Vector2(x, size.y)]), Kit.LIGHT, 5.0, 12.0, 9.0)

	func _place(id: String, place: Dictionary) -> void:
		var spot := at(place.pos)
		var town: bool = "sh" in place.type
		var font: Font = Kit.theme().get_font("font", "Nom") if town else Kit.theme().default_font
		var big := 34 if town else 20
		if town:
			var d := 32.0
			var diamond := PackedVector2Array([spot + Vector2(0, -d), spot + Vector2(d, 0), spot + Vector2(0, d), spot + Vector2(-d, 0)])
			draw_colored_polygon(diamond, Kit.LIGHT)
			diamond.append(diamond[0])
			draw_polyline(diamond, Kit.DARK, 4.0, true)
			draw_texture_rect(Kit.icon_texture("shox_qora"), Rect2(spot - Vector2(20, 20), Vector2(40, 40)), false, Kit.RED)
		else:
			draw_circle(spot, 17, Kit.DARK)
			draw_circle(spot, 14, Kit.LIGHT)
			var what := "shox"
			for t: Array in [["y", "xavf"], ["q", "suv"], ["r", "qonish"], ["o", "qonish"], ["k", "kun"]]:
				if t[0] in place.type:
					what = t[1]
					break
			draw_texture_rect(Kit.icon_texture(what + "_qora"), Rect2(spot - Vector2(12, 12), Vector2(24, 24)), false)
		var name := Loc.letters(place.name)
		var text_at := spot + Vector2(38 if town else 23, 11 if town else 7)
		var length := font.get_string_size(name, HORIZONTAL_ALIGNMENT_LEFT, -1, big).x
		if text_at.x + length > size.x - right:
			text_at = spot + Vector2(-length / 2.0, 62 if town else 38)
			text_at.x = minf(text_at.x, size.x - right - length - 6.0)
		draw_string_outline(font, text_at, name, HORIZONTAL_ALIGNMENT_LEFT, -1, big, 9, Kit.DARK)
		draw_string(font, text_at, name, HORIZONTAL_ALIGNMENT_LEFT, -1, big, Kit.LIGHT)

	## Cuts the corners of a river, only for the eye.
	func _round(line: PackedVector2Array) -> PackedVector2Array:
		for times in 3:
			var out := PackedVector2Array([line[0]])
			for i in range(1, line.size()):
				out.append(line[i - 1].lerp(line[i], 0.25))
				out.append(line[i - 1].lerp(line[i], 0.75))
			out.append(line[-1])
			line = out
		return line

	func _screen(line: PackedVector2Array) -> PackedVector2Array:
		var out := PackedVector2Array()
		for p in line:
			out.append(at(p))
		return out

	func _dashes(line: PackedVector2Array, color: Color, wide: float, dash: float, gap: float) -> void:
		var length := Land.length(line)
		var gone := 0.0
		while gone < length:
			draw_line(Land.point(line, gone), Land.point(line, minf(gone + dash, length)), color, wide)
			gone += dash + gap
