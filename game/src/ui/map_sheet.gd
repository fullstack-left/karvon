class_name MapSheet
extends Control
## The map itself: a picture of the real land (scripts/xarita.py) with roads,
## names and small painted buildings on it. It moves under one finger, grows
## under two, and tells which place was tapped.

signal tapped(place: String) # "" beside everything

const LAND := Rect2(-3400, -2000, 8400, 4900) # metres of the picture, as in scripts/xarita.py
const EDGE := Vector2(210, 130) # pixels kept free for the towns at the edge and their names
const TOWN := 118.0 # pixels of a town's picture at the usual zoom
const SMALL := 58.0
const STILL := 14.0 # a finger that moved less has tapped
const INK := Color("#3A2418")
const NAMES := {"sand": Color(0.36, 0.20, 0.08, 0.62), "green": Color(0.13, 0.22, 0.06, 0.75),
		"rock": Color(0.20, 0.12, 0.08, 0.85), "water": Color(0.05, 0.22, 0.33, 0.95)}

static var _speaks := "" # the language of `book`
static var book: Dictionary = {}

var game: Game
var k: Karvon
var map: Dictionary
var road := "" # the chosen one
var to := "" # the chosen place
var lit := "" # the only place that matters on the first trip
var open_roads: Array[String] = [] # those that begin here
var zoom := 0.0 # pixels per metre
var middle := Vector2.ZERO
var right := 0.0 # width covered by the card
var walker := Vector2.INF
var _picture: Texture2D = load("res://assets/ui/xarita/yer.webp")
var _pictures := {}
var _fingers := {}
var _down := Vector2.INF
var _gone := 0.0
var _over := Control.new() # what moves by itself: arrows and the caravan
var _time := 0.0
var _tween: Tween


func _init(g: Game) -> void:
	game = g
	k = g.k
	map = k.world.map
	clip_contents = true
	if book.is_empty() or _speaks != Loc.language:
		book = Loc.read("res://data/xarita.json")
		Loc.put(book, book)
		_speaks = Loc.language
	for id: String in book.places:
		var name: String = book.places[id].picture
		_pictures[name] = load("res://assets/ui/xarita/%s.png" % name)
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_over.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_over.set_anchors_preset(Control.PRESET_FULL_RECT)
	_over.draw.connect(_draw_over)
	add_child(_over)


func _process(delta: float) -> void:
	_time += delta
	_over.queue_redraw()


# --- where one looks ---------------------------------------------------------

## The whole land that is open, or what is around the caravan.
func show_all() -> void:
	var box := Rect2(here(), Vector2.ZERO)
	for r: String in map.roads:
		if _open(r):
			for p: Vector2 in map.roads[r].line:
				box = box.expand(p)
	_fit(box.grow(60), false)


func _open(r: String) -> bool:
	return map.roads[r].ends.all(func(t: String) -> bool: return int(map.places[t].region) <= int(k.flags.region))


## Brings these places into the part that no card covers.
func show_way(line: PackedVector2Array) -> void:
	var box := Rect2(line[0], Vector2.ZERO)
	for p in line:
		box = box.expand(p)
	_fit(box.grow(60), true)


func _fit(box: Rect2, softly: bool) -> void:
	var screen := size if size.x > 1.0 else get_viewport_rect().size
	var room := Vector2(screen.x - right, screen.y) - EDGE
	var goal := clampf(minf(room.x / box.size.x, room.y / box.size.y), _least(), 1.1)
	var there := box.get_center()
	if _tween:
		_tween.kill()
	if not softly or zoom == 0.0 or not is_inside_tree():
		zoom = goal
		middle = there
		_keep_inside()
		return
	_tween = create_tween().set_parallel().set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	_tween.tween_property(self, "zoom", goal, 0.45)
	_tween.tween_property(self, "middle", there, 0.45)
	_tween.tween_method(func(_t: float) -> void: _keep_inside(), 0.0, 1.0, 0.45)


## No edge of the picture is ever seen.
func _least() -> float:
	var screen := size if size.x > 1.0 else get_viewport_rect().size
	return maxf(screen.x / LAND.size.x, screen.y / LAND.size.y)


func _keep_inside() -> void:
	var screen := size if size.x > 1.0 else get_viewport_rect().size
	zoom = clampf(zoom, _least(), 1.4)
	# The card moves the middle of the free part to the left
	var from := Vector2((screen.x - right) / 2.0, screen.y / 2.0) / zoom
	var till := Vector2((screen.x + right) / 2.0, screen.y / 2.0) / zoom
	middle.x = clampf(middle.x, LAND.position.x + from.x, maxf(LAND.position.x + from.x, LAND.end.x - till.x))
	middle.y = clampf(middle.y, LAND.position.y + from.y, maxf(LAND.position.y + from.y, LAND.end.y - from.y))
	queue_redraw()


func at(pos: Vector2) -> Vector2:
	var p := (pos - middle) * zoom
	return Vector2((size.x - right) / 2.0 + p.x, size.y / 2.0 - p.y)


func here() -> Vector2:
	if walker != Vector2.INF:
		return walker
	return map.places[k.city].pos if k.state == Karvon.State.TOWN else game.world.rider.place


# --- fingers -----------------------------------------------------------------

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
			_gone = 999.0
		else:
			_pan(event.relative)
		_fingers[event.index] = event.position
	elif event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT and _fingers.is_empty():
		_pan(event.relative)
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT: # a finger makes these as well
		if event.pressed:
			_down = event.position
			_gone = 0.0
		elif _down != Vector2.INF:
			_down = Vector2.INF
			if _gone < STILL:
				tapped.emit(place_at(event.position))
	elif event is InputEventMouseButton and event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		_grow(1.1 if event.button_index == MOUSE_BUTTON_WHEEL_UP else 0.9)


func _pan(by: Vector2) -> void:
	_gone += by.length()
	if _tween:
		_tween.kill()
	middle += Vector2(-by.x, by.y) / zoom
	_keep_inside()


func _grow(factor: float) -> void:
	if _tween:
		_tween.kill()
	zoom *= factor
	_keep_inside()


## The place under a finger. Towns are wide, the rest needs a closer hit.
func place_at(spot: Vector2) -> String:
	var best := ""
	var least := 1.0
	for id: String in map.places:
		if not shown(id):
			continue
		var town: bool = "sh" in map.places[id].type
		var far := (at(map.places[id].pos) - Vector2(0, 26 if town else 8)).distance_to(spot) / (86.0 if town else 40.0)
		if far < least:
			least = far
			best = id
	return best


## Known places. What stands at the walls of a town is seen only from close by.
func shown(id: String) -> bool:
	if "sh" in map.places[id].type:
		return true
	if not k.places.has(id):
		return false
	return zoom > 0.75 or id == to or not map.places.values().any(func(p: Dictionary) -> bool:
		return "sh" in p.type and p.pos.distance_to(map.places[id].pos) < 260.0)


## The caravan goes along the line from one mark to the other.
func walk(line: PackedVector2Array, from: float, till: float) -> void:
	var tween := create_tween()
	tween.tween_method(func(gone: float) -> void: walker = Land.point(line, gone), from, maxf(from + 1.0, till), 0.6)
	await tween.finished


# --- drawing -----------------------------------------------------------------

func _draw() -> void:
	var corner := at(Vector2(LAND.position.x, LAND.end.y))
	draw_texture_rect(_picture, Rect2(corner, LAND.size * zoom), false)
	for n: Dictionary in book.names:
		_name(n)
	_storm()
	for r: String in map.roads:
		if r != road and _open(r):
			_road(map.roads[r].line, false, r in open_roads)
	if road != "":
		_road(map.roads[road].line, true, true)
	var ids: Array = map.places.keys().filter(shown)
	ids.sort_custom(func(a: String, b: String) -> bool: return map.places[a].pos.y > map.places[b].pos.y)
	for id: String in ids:
		if not "sh" in map.places[id].type:
			_place(id, false)
	for id: String in ids:
		if "sh" in map.places[id].type:
			_place(id, true)


## White strip with a dark edge and a stitch after every day, as on old maps.
func _road(line: PackedVector2Array, chosen: bool, near: bool) -> void:
	var p := PackedVector2Array()
	for v in _round(line):
		p.append(at(v))
	var wide := 9.0 if chosen else (5.5 if near else 3.5)
	draw_polyline(p, Color(INK, 0.9 if near else 0.55), wide + 5.0, true)
	draw_polyline(p, Kit.YELLOW if chosen else Color(Kit.LIGHT, 1.0 if near else 0.75), wide, true)
	for v in p:
		draw_circle(v, wide / 2.0, Kit.YELLOW if chosen else Color(Kit.LIGHT, 1.0 if near else 0.75))
	var length := Land.length(line)
	var gone: float = map.speed
	while near and gone < length - 60.0:
		var a := at(Land.point(line, gone))
		var way := (at(Land.point(line, gone + 5.0)) - a).normalized().orthogonal() * (wide * 0.9)
		draw_line(a - way, a + way, INK, 4.0)
		gone += map.speed


## A road has no sharp corners. Only for the eye: days are counted on the real line.
func _round(line: PackedVector2Array) -> PackedVector2Array:
	for times in 3:
		var out := PackedVector2Array([line[0]])
		for i in range(1, line.size()):
			var cut := 0.22
			out.append(line[i - 1].lerp(line[i], cut))
			out.append(line[i].lerp(line[i - 1], cut))
		out.append(line[-1])
		line = out
	return line


func _place(id: String, town: bool) -> void:
	var spot := at(map.places[id].pos)
	if not Rect2(Vector2.ZERO, size).grow(120).has_point(spot):
		return
	var closed: bool = int(map.places[id].region) > int(k.flags.region)
	var chosen := id == to
	var big := clampf(zoom / 0.5, 0.78, 1.35) * (TOWN if town else SMALL) * (1.14 if chosen else 1.0)
	draw_set_transform(spot + Vector2(0, big * 0.02), 0.0, Vector2(1.0, 0.36))
	draw_circle(Vector2.ZERO, big * 0.52, Color(INK, 0.32))
	if chosen or id == k.city and k.state == Karvon.State.TOWN:
		draw_arc(Vector2.ZERO, big * 0.64, 0.0, TAU, 48, Kit.YELLOW if chosen else Kit.LIGHT, 6.0, true)
	draw_set_transform(Vector2.ZERO)
	draw_texture_rect(_pictures[picture_of(k, id)], Rect2(spot - Vector2(big / 2.0, big * 0.84), Vector2(big, big)), false,
			Color(0.72, 0.62, 0.55, 0.8) if closed else Color.WHITE)
	var words := game.place_name(id)
	var font: Font = Kit.theme().get_font("font", "Nom") if town else Kit.theme().default_font
	var letters := 27 if town else 17
	if not town and zoom < 0.36 and not chosen:
		return # too many names on a small map
	var wide := font.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, letters).x
	if town:
		var ribbon := Rect2(spot.x - wide / 2.0 - 16.0, spot.y + big * 0.17, wide + 32.0, 38.0)
		draw_style_box(Kit.theme().get_stylebox("panel", "Yorliq"), ribbon)
		draw_string(font, ribbon.position + Vector2(16, 28), words, HORIZONTAL_ALIGNMENT_LEFT, -1, letters, Kit.YELLOW if chosen else Kit.LIGHT)
	else:
		var under := Vector2(spot.x - wide / 2.0, spot.y + big * 0.16 + 17.0)
		draw_string_outline(font, under, words, HORIZONTAL_ALIGNMENT_LEFT, -1, letters, 7, Color(1.0, 0.95, 0.84, 0.85))
		draw_string(font, under, words, HORIZONTAL_ALIGNMENT_LEFT, -1, letters, INK)


## A fort of one's own is seen on the map as it has grown.
static func picture_of(who: Karvon, id: String) -> String:
	if Fort.at(who, id):
		return "qala" if int(who.fort.step) >= 2 else "chodir"
	return book.places[id].picture


## Names of deserts, mountains and rivers lie along them, letter by letter.
func _name(n: Dictionary) -> void:
	var font: Font = Kit.theme().default_font
	var letters := int(clampf(n.size * zoom, 9.0, 96.0))
	var words := Loc.letters(n.text)
	var step: float = letters * 0.62 * float(n.wide)
	var spot := at(Vector2(n.at[0], n.at[1]))
	draw_set_transform(spot, -deg_to_rad(n.turn))
	for i in words.length():
		var wide := font.get_string_size(words[i], HORIZONTAL_ALIGNMENT_LEFT, -1, letters).x
		draw_string(font, Vector2((i - (words.length() - 1) / 2.0) * step - wide / 2.0, letters * 0.35), words[i], HORIZONTAL_ALIGNMENT_LEFT, -1, letters, NAMES[n.kind])
	draw_set_transform(Vector2.ZERO)


## Lands of later chapters lie under flying sand.
func _storm() -> void:
	if int(k.flags.region) < 2:
		_sand(-190.0, -900.0)
	if int(k.flags.region) < 3:
		_sand(2110.0, 2700.0)


## Thin at `from`, thick beyond `till`, to the edge of the picture.
func _sand(from_x: float, till_x: float) -> void:
	var from := at(Vector2(from_x, 0)).x
	var till := at(Vector2(till_x, 0)).x
	var edge := size.x if till > from else 0.0
	if from <= 0.0 if till < from else from >= size.x:
		return
	var thin := Color(0.62, 0.46, 0.30, 0.0)
	var thick := Color(0.55, 0.40, 0.26, 0.80)
	draw_polygon(PackedVector2Array([Vector2(from, 0), Vector2(from, size.y), Vector2(till, size.y), Vector2(till, 0)]), PackedColorArray([thin, thin, thick, thick]))
	if (edge - till) * (till - from) > 0.0:
		draw_rect(Rect2(minf(till, edge), 0, absf(edge - till), size.y), thick)


## Where the errands lead: a den, three guesses, the two marks of a torn map.
func _errands() -> void:
	for s: Array in Board.spots(k):
		if s[0].kind == "xazina":
			var a := at(map.places[s[0].a].pos)
			var b := at(map.places[s[0].b].pos)
			_over.draw_dashed_line(a, b, Color(INK, 0.9), 7.0, 18.0)
			_over.draw_dashed_line(a, b, Kit.YELLOW, 3.5, 18.0)
			for end in [a, b]:
				_over.draw_arc(end, 24.0 + 3.0 * sin(_time * 4.0), 0.0, TAU, 32, Kit.YELLOW, 4.0, true)
			continue
		var spot := at(s[2])
		var big := 25.0 + 2.0 * sin(_time * 4.0)
		_over.draw_circle(spot, big + 4.0, Kit.LIGHT)
		_over.draw_circle(spot, big, Kit.BLUE if s[0].kind == "qidiruv" else Kit.RED)
		_over.draw_texture_rect(Kit.icon_texture("tuya_oq" if s[0].kind == "qidiruv" else "xavf_oq"), Rect2(spot - Vector2(17, 17), Vector2(34, 34)), false)


func _draw_over() -> void:
	_errands()
	if walker == Vector2.INF and to == "" and k.state == Karvon.State.TOWN: # where one can go from here
		for r in open_roads:
			var end := at(map.places[Road.other_end(k, r)].pos)
			if lit != "" and Road.other_end(k, r) != lit:
				continue
			var tip := end - Vector2(0, clampf(zoom / 0.5, 0.78, 1.35) * TOWN * 0.95 + 8.0 * sin(_time * 4.0))
			var shape := PackedVector2Array([tip, tip + Vector2(-20, -26), tip + Vector2(20, -26)])
			_over.draw_colored_polygon(shape, Kit.YELLOW)
			shape.append(tip)
			_over.draw_polyline(shape, INK, 4.0, true)
			if lit != "":
				_glow(end)
	var spot := at(here())
	if k.state == Karvon.State.TOWN and walker == Vector2.INF:
		spot += Vector2(clampf(zoom / 0.5, 0.78, 1.35) * TOWN * 0.52, 6.0)
	_over.draw_texture_rect(Kit.icon_texture("osma_sariq"), Rect2(spot - Vector2(34, 74), Vector2(68, 66)), false)
	_over.draw_texture_rect(Kit.icon_texture("tuya_qora"), Rect2(spot - Vector2(23, 68), Vector2(46, 46)), false)


## Rings that run out from the place to go to, and the guiding star over it.
func _glow(end: Vector2) -> void:
	var big := clampf(zoom / 0.5, 0.78, 1.35) * TOWN
	for i in 3:
		var run := fmod(_time * 0.55 + i / 3.0, 1.0)
		_over.draw_set_transform(end, 0.0, Vector2(1.0, 0.42))
		_over.draw_arc(Vector2.ZERO, big * (0.5 + run * 0.6), 0.0, TAU, 56, Color(1.0, 0.86, 0.42, 1.0 - run), 7.0, true)
	_over.draw_set_transform(Vector2.ZERO)
	Nudge.star(_over, end - Vector2(0, big * 0.95 + 58.0), 22.0 + 5.0 * sin(_time * 4.2), _time)
