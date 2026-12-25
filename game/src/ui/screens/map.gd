class_name MapScreen
extends Screen
## The map. In a town one taps the place to go to, and a card tells what the
## way costs and what is dear there. On the way it shows where one is, and a
## hired guide can take the caravan to the end of the road in a few seconds.

const CARD := 448.0

var to := "" # the place tapped
var road := "" # the way to it, or the first stretch of the way
var sheet: MapSheet
var _over := Control.new() # everything but the land
var _moving := false


func _init(owner_game: Game) -> void:
	super(owner_game)
	add_child(Cover.new(MapSheet.INK)) # the land outside need not be drawn
	sheet = MapSheet.new(game)
	sheet.set_anchors_preset(Control.PRESET_FULL_RECT)
	sheet.tapped.connect(choose)
	sheet.lit = Nudge.town(k) if Nudge.want(k) == "yol" else ""
	add_child(sheet)
	_over.set_anchors_preset(Control.PRESET_FULL_RECT)
	_over.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_over)
	if k.state == Karvon.State.TOWN:
		sheet.open_roads = Road.options(k)
	else:
		sheet.right = CARD + 18.0 + game.safe.y


func _ready() -> void:
	refresh()
	sheet.show_all()


## The land stays, only what lies on it is made anew.
func refresh() -> void:
	Kit.clear(_over)
	_build()


func _build() -> void:
	if not _moving:
		var b := Kit.button("", "TugmaNil", back, "ortga_oq", 66)
		b.custom_minimum_size = Vector2(76, 66)
		b.position = Vector2(18 + game.safe.x, 14)
		_over.add_child(b)
	var inside: Control
	if _moving:
		_strip(Loc.t("xarita.yolda", {"kun": k.day, "n": roundi(k.water)}))
		return
	elif to != "":
		inside = _place_card()
	elif k.state == Karvon.State.TOWN:
		_strip(Loc.t("xarita.bos"))
		return
	else:
		inside = _here()
	var paper := Kit.panel("PanelOq", inside)
	paper.custom_minimum_size.x = CARD
	var hold := Kit.margins(Kit.column([paper], 0, BoxContainer.ALIGNMENT_END), 0, 12, 14 + game.safe.y, 12)
	hold.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hold.get_child(0).mouse_filter = Control.MOUSE_FILTER_IGNORE
	_over.add_child(hold)
	hold.set_anchors_and_offsets_preset(Control.PRESET_RIGHT_WIDE)
	hold.grow_horizontal = Control.GROW_DIRECTION_BEGIN


## One line at the top of the map.
func _strip(text: String) -> void:
	var line := Kit.panel("Xabar", Kit.row([Kit.icon("tuya_qora", 40), Kit.label(text, "NomQora")], 12))
	Kit.mute(line)
	_over.add_child(line)
	line.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	line.grow_horizontal = Control.GROW_DIRECTION_BOTH
	line.position.y = 12


# --- choosing ----------------------------------------------------------------

## A place was tapped: "" puts the card away.
func choose(id: String) -> void:
	if _moving:
		return
	to = id
	road = ""
	if id != "" and k.state == Karvon.State.TOWN and id != k.city:
		var ways := _ways(id)
		if not ways.is_empty():
			road = ways[0]
	Sound.play("interfeys/ui_charm", 0.7)
	_show()


func _show() -> void:
	sheet.to = to
	sheet.road = road
	sheet.right = CARD + 18.0 + game.safe.y if to != "" or k.state != Karvon.State.TOWN else 0.0
	refresh()
	if road != "":
		sheet.show_way(k.world.map.roads[road].line)
	elif to != "" and to != k.city:
		sheet.show_way(PackedVector2Array([sheet.here(), k.world.map.places[to].pos]))
	else:
		sheet.queue_redraw()


## Roads from here that lead to this place, by it, or on the way to it; the two nearest.
func _ways(id: String) -> Array[String]:
	var next := id
	var by: Array[String] = []
	if "sh" in k.world.map.places[id].type:
		var stretch := Land.route(k.world.map, k.city, id, k.open_cities())
		if stretch.is_empty():
			return by
		next = stretch[0]
	var far := {}
	for r in sheet.open_roads:
		far[r] = 0.0 if Road.other_end(k, r) == next else float(Land.nearest(k.world.map.roads[r].line, k.world.map.places[id].pos).far)
		if far[r] <= k.world.map.reach:
			by.append(r)
	if by.size() > 2: # all roads out of Samarqand pass the inn at its gate
		by.sort_custom(func(a: String, b: String) -> bool: return far[a] < far[b])
	return by.slice(0, 2)


# --- the card ----------------------------------------------------------------

func _place_card() -> Control:
	var spec: Dictionary = MapSheet.book.places[to]
	var picture := TextureRect.new()
	picture.texture = load("res://assets/ui/xarita/%s.png" % MapSheet.picture_of(k, to))
	picture.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.custom_minimum_size = Vector2(84, 84)
	var pocket := PanelContainer.new()
	pocket.add_theme_stylebox_override("panel", Kit.pocket())
	pocket.add_child(picture)
	var close_it := closer()
	close_it.pressed.disconnect(back)
	close_it.pressed.connect(choose.bind(""))
	var name := Kit.para(game.place_name(to), "SarlavhaQora")
	Kit.small(name, 34 if game.place_name(to).length() < 14 else 26)
	var body: Array = [Kit.row([pocket, Kit.wide(name), close_it], 14)]
	if road == "" or not game.trip.knows(road): # who has been there knows it, and the card has one button more
		body.append(Kit.para(spec.text, "IzohQora"))
	if to == k.city and k.state == Karvon.State.TOWN:
		body.append(Kit.label(Loc.t("xarita.shu_yer"), "NomQora"))
	elif road != "":
		body.append_array(_way())
	elif k.state == Karvon.State.TOWN:
		var closed: bool = int(k.world.map.places[to].region) > int(k.flags.region)
		body.append(HSeparator.new())
		body.append(Kit.para(Loc.t("xarita.yopiq" if closed else "xarita.yolsiz"), "MatnQora"))
	elif Beasts.has_guide(k):
		body.append(_skip_button())
	return Kit.column(body, 8)


## Everything about the chosen road, and the ways to take it.
func _way() -> Array:
	var p := Road.preview(k, road)
	var out: Array = []
	var ways := _ways(to)
	if ways.size() > 1:
		var tabs := Kit.row([], 6)
		for r in ways:
			var t := Kit.small(Kit.button(k.world.map.roads[r].name, "TugmaKul", func() -> void:
				road = r
				_show(), "", 60), 24) as Button
			t.toggle_mode = true
			t.set_pressed_no_signal(r == road)
			tabs.add_child(Kit.wide(t))
		out.append(tabs)
	else:
		out.append(Kit.label(k.world.map.roads[road].name, "NomQora"))
	var facts := Kit.row([], 10)
	for f: Array in [["kun", p.days, "xarita.kun"], ["tanga", Loc.number(p.cost + p.toll), "xarita.tanga"], ["xavf", "%d%%" % p.risk, "xarita.xavf"]]:
		var n := Kit.label(str(f[1]), "NomQora")
		if f[0] == "xavf" and p.risk >= 25:
			n.add_theme_color_override("font_color", Kit.RED)
		facts.add_child(Kit.wide(Kit.row([Kit.icon(f[0] + "_qora", 40), Kit.column([n, Kit.label(Loc.t(f[2]), "IzohQora")], -10)], 6)))
	out.append(facts)
	out.append(Kit.small(Kit.para(_advice(p), "IzohQora"), 20))
	out.append(_dear(p.to, p.days))
	var go := Kit.button(Loc.t("xarita.chiqish"), "TugmaSariq", func() -> void: game.ride_out(road), "tuya_qora", 84)
	out.append(Nudge.light(go, sheet.lit == to and to != ""))
	out.append(_guide())
	if game.trip.knows(road):
		out.append(Kit.small(Kit.button(Loc.t("xarita.otkaz"), "TugmaYashil", _send, "", 64), 26))
	return out


## A man who leads: the caravan follows him by itself and one only watches.
func _guide() -> Button:
	var price := Beasts.guide_price(k, road)
	var b := Kit.button(Loc.t("xarita.yolboshchi_tekin") if price == 0 else Loc.t("xarita.yolboshchi", {"n": price}), "TugmaNil", func() -> void:
		if Beasts.hire_guide(k, road):
			game.ride_out(road), "", 72)
	b.icon = load("res://assets/ui/rasm/yolboshchi.png")
	b.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	b.add_theme_constant_override("icon_max_width", 56)
	b.disabled = k.money < price
	return Kit.small(b, 25)


func _skip_button() -> Button:
	return Kit.small(Kit.button(Loc.t("xarita.otkaz"), "TugmaSariq", func() -> void:
		close()
		game.leader.skip(), "tez_qora", 76), 27)


## What one carries that brings more there; with empty bags, what to take.
func _dear(town: String, days: int) -> Control:
	var goods: Array = k.world.goods.keys().filter(func(g: String) -> bool: return Market.sellable(k, g) > 0)
	var loaded := not goods.is_empty()
	if not loaded:
		goods = k.open_goods().filter(func(g: String) -> bool: return Market.in_stock(k, g))
	var list := []
	for g: String in goods:
		var there: float = Market.estimate(k, town, g, k.day + days) * (1.0 - k.world.market.seller_cut)
		var from: float = Market.sell_price(k, g) if loaded else Market.buy_price(k, g)
		list.append([g, there, there / from - 1.0])
	list.sort_custom(func(a: Array, b: Array) -> bool: return a[2] > b[2])
	var row := Kit.row([], 4)
	for l: Array in list.slice(0, 3):
		row.add_child(Kit.wide(Kit.row([Kit.picture(l[0], 46), Kit.column([Kit.small(Kit.label(Loc.number(roundi(l[1])), "NomQora"), 22), Trend.tag(l[2], 17)], -8)], 4, BoxContainer.ALIGNMENT_CENTER)))
	return Kit.column([Kit.small(Kit.label(Loc.t("xarita.yuking" if loaded else "xarita.olib_bor", {"shahar": game.place_name(town)}), "IzohQora"), 19), row], 2)


## What one would say to a friend who takes this road.
func _advice(p: Dictionary) -> String:
	var said: Array[String] = []
	if "sh" in k.world.map.places[to].type and p.to != to:
		said.append(Loc.t("xarita.orqali", {"shahar": game.place_name(to), "orqali": game.place_name(p.to)}))
	said.append(Loc.t("xarita.yetasan", {"shahar": game.place_name(p.to), "kun": k.day + p.days}))
	var o: Dictionary = k.orders.get(p.to, {})
	if not o.is_empty() and p.to in Deals.known_orders(k):
		said.append(Loc.t("xarita.ulgurasan" if k.day + p.days <= o.until else "xarita.kechikasan", {"n": o.units, "mol": k.world.goods[o.good].name.to_lower()}))
	if p.thirst > 0:
		said.append(Loc.t("xarita.suvsiz", {"n": p.thirst}))
	if p.toll > 0:
		said.append(Loc.t("xarita.tamga", {"n": Loc.number(p.toll)}))
	if p.risk >= 15:
		k.guards += 5
		var with_more: int = Road.preview(k, road).risk
		k.guards -= 5
		said.append(Loc.t("xarita.qoriqchi", {"n": k.guards, "ko'p": k.guards + 5, "p": with_more}))
	return " ".join(said)


func _here() -> Control:
	var zone := Land.zone(k.world.map, game.world.rider.place)
	var list: Array = [
		Kit.label(zone.name, "SarlavhaQora"),
		Kit.para(Loc.t("xarita.hozir", {"kun": k.day, "suv": roundi(k.water), "qum": Loc.t("xarita.suv_ketadi" if zone.get("dry", false) else "xarita.suv_bor")}), "MatnQora"),
		HSeparator.new(), Kit.para(Story.journal(k), "IzohQora")]
	if Beasts.has_guide(k):
		list.append(_skip_button())
	list.append(Kit.button(Loc.t("davom"), "TugmaNil" if Beasts.has_guide(k) else "TugmaSariq", back, "tuya_oq" if Beasts.has_guide(k) else "tuya_qora", 76))
	return Kit.column(list, 8)


# --- the caravan goes by itself ----------------------------------------------

## From a town, along a road the player has ridden before.
func _send() -> void:
	game.goal = Road.other_end(k, road)
	Road.depart(k, road)
	run(0.0)


## Day after day over the map, till the gate. `along`: metres already behind.
func run(along: float) -> void:
	_moving = true
	to = ""
	road = k.trip.road
	sheet.to = ""
	sheet.road = road
	sheet.right = 0.0
	sheet.walker = Land.point(k.trip.line, along)
	refresh()
	sheet.show_way(k.trip.line)
	game.later(func() -> void:
		var before := Tally.take(k)
		while k.state == Karvon.State.ROAD:
			var line: PackedVector2Array = k.trip.line
			var length: float = k.trip.length
			var out := Road.next_day(k)
			var till: float = k.trip.gone if k.trip.has("gone") else length
			if till > along:
				await sheet.walk(line, along, minf(till, length))
				along = till
			refresh()
			if k.state == Karvon.State.TOWN:
				break
			var way := (Land.point(line, minf(along + 20.0, length)) - Land.point(line, minf(along, length - 20.0))).angle()
			game.world.rider.put(sheet.walker, way) # a game saved now goes on from here
			var stops: Array = out.get("places", []).filter(game.stops.waits)
			var met: bool = out.has("attack") or out.has("event")
			if met or not stops.is_empty() or not Story.open(k, out.zone).is_empty():
				game.stand_on_road(sheet.walker, way)
			for place: String in stops:
				await game.stops.call_at(place)
			if met:
				await game.settle()
			else:
				await game.tale.scenes(out.zone)
		_moving = false
		game.come_to_town()
		await game.stops.robbery.gate(k.city, true)
		await game.tale.report(before)
		game.save()
		game.back_to_town())


func back() -> void:
	if _moving:
		return
	if to != "" and k.state == Karvon.State.TOWN:
		choose("")
	else:
		close()
