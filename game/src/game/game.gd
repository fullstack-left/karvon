class_name Game
extends Node
## Holds one journey together: the rules (k), the land (world), the ride
## between them (trip) and the windows on top. Everything the player goes
## through is a job in a queue, one after the other, so two scenes can never
## talk at once. While a job or a window is open the world stands still.

const MENU_PLACE := Vector2(-560, 820)

static var _go_on := false # after the quality was changed: straight back into the journey

var data: Dictionary = Karvon.load_world()
var talk: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/talk.json"))
var k: Karvon
var world: World
var trip: Journey
var hud: Hud
var sound: Sound
var at_fire := false
var held := false # a scene without words is being played
var touch: Touch
var glass := CanvasLayer.new() # windows
var windows: Array[Screen] = []
var jobs: Array[Callable] = []
var busy := false
var _shift := 0 # a scene that was left half way must not hold up the next journey
var tale: Tale
var stops: Stops
var leader: Leader
var intro: Prologue # while it plays there is no journey yet
var goal := "" # the town chosen on the map
var fast := false
var safe := Vector2.ZERO # camera cut-outs left and right, in design pixels


func _ready() -> void:
	get_tree().set_auto_accept_quit(false)
	get_tree().quit_on_go_back = false
	Options.load_file()
	Quality.choose(Options.quality)
	Quality.apply(get_viewport())
	world = World.new(data.map)
	add_child(world)
	sound = Sound.new(self)
	add_child(sound)
	touch = Touch.new(world.rider, world.rig)
	hud = Hud.new(self)
	var low := CanvasLayer.new()
	low.add_child(touch)
	low.add_child(hud)
	add_child(low)
	glass.layer = 2
	add_child(glass)
	var top := CanvasLayer.new()
	top.set_script(preload("res://src/ui/fps.gd"))
	top.layer = 3
	top.name = "Fps"
	add_child(top)
	world.rider.stopped_by.connect(_stopped)
	_safe_area()
	get_viewport().size_changed.connect(_safe_area)
	add_child(Guard.new(self))
	if DisplayServer.get_name() == "headless":
		begin()
	else:
		add_child(Warm.new(self))


## Everything is read: the menu, or straight on after a change of quality.
func begin() -> void:
	menu()
	if _go_on:
		_go_on = false
		load_game()


# --- a journey begins, goes on, ends ----------------------------------------

func menu() -> void:
	_drop_windows()
	_forget_jobs()
	world.riding = false
	hud.visible = false
	touch.visible = false
	world.put(MENU_PLACE, 0.22)
	world.clock.time = 90.3 # the hour when the Seven Bandits stand like a camel
	world.look(world.ground.spot(MENU_PLACE - Vector2(3.3, 5.0)) + Vector3.UP * 0.5, Vector2(0.74, -0.12), 84.0)
	open(MenuScreen.new(self))


## The first journey from the menu: the prologue, then Samarqand.
func begin_story() -> void:
	_drop_windows()
	k = null
	intro = Prologue.new(self)
	add_child(intro)
	var played := intro
	await intro.play()
	intro = null
	new_game()
	played.leave()


func new_game(seed_value := 0) -> void:
	var rng := RandomNumberGenerator.new()
	rng.randomize()
	_begin(Karvon.new(data, seed_value if seed_value != 0 else int(rng.randi()), true), {})
	later(func() -> void: await say("", talk.prologue["M.3"], Loc.t("boshi")))
	later(tale.scenes.bind(k.city))
	later(town)


func load_game() -> bool:
	var saved := Save.read(data)
	if saved.is_empty():
		return false
	_begin(saved.k, saved.extra)
	if k.state == Karvon.State.TOWN:
		later(town)
	else:
		later(settle)
	return true


func _begin(journey: Karvon, extra: Dictionary) -> void:
	_drop_windows()
	_forget_jobs()
	k = journey
	goal = extra.get("goal", "")
	fast = false
	trip = Journey.new(k, world.clock)
	tale = Tale.new(self, extra.get("told", []))
	stops = Stops.new(self)
	leader = Leader.new(self)
	for link: Array in [[world.traffic.met, stops.passer], [world.birds.flew, Sound.play.bind("tovush/qanot", 0.7)]]:
		for old: Dictionary in link[0].get_connections():
			link[0].disconnect(old.callable)
		link[0].connect(link[1])
	trip.found.connect(func(id: String) -> void: hud.note(Loc.t("topildi", {"joy": place_name(id)}), "xarita"))
	trip.came.connect(func(id: String) -> void: later(stops.at_place.bind(id)))
	trip.post_near.connect(func(id: String) -> void: later(stops.toll.bind(id)))
	trip.post_dodged.connect(func(_id: String, seen: bool) -> void:
		hud.note(Loc.t("post.tutildi" if seen else "post.otdi"), "tamga", not seen))
	trip.ferry_near.connect(func(id: String) -> void: later(stops.ferry.bind(id)))
	trip.at_gate.connect(func(id: String) -> void: later(arrive.bind(id)))
	trip.day_over.connect(_day_over)
	trip.closed.connect(func(_region: int) -> void: hud.note(Loc.t("yopiq_yer"), "xavf", false))
	world.rider.gate = trip.open_at
	leader.follow()
	world.clock.day = k.day
	muster()
	hud.visible = true
	touch.visible = true
	if k.state == Karvon.State.TOWN:
		_stand_in_square()
	else:
		world.clock.time = extra.get("time", 10.0)
		trip.asked = extra.get("asked", false)
		world.put(extra.get("place", k.trip.get("pos", Vector2(900, 0))), extra.get("way", 0.0))
		trip.resume(world.rider.place)
		if goal != "":
			_take_road(Land.road_to(k.world.map, goal, world.rider.place))


func save() -> void:
	if k == null:
		return
	Save.write(k, {
		"place": world.rider.place, "way": world.rider.heading, "time": world.clock.time, "asked": trip.asked,
		"told": tale.told, "goal": goal,
	})


## As many animals behind as the caravan has, with bales as it is loaded.
## Horses go first, for those who look out; the carts close the line.
func muster() -> void:
	var line: Array = []
	for i in int(k.beasts.ot):
		line.append([["ot_saman", "ot_jiyron", "ot_qora"][i % 3], false])
	var others := int(k.beasts.eshak + k.beasts.arava)
	var camels := mini(k.camels - 1, Caravan.MOST - line.size() - others)
	var full := ceili(k.fullness() * (camels + others)) # so many carry something
	for i in camels:
		line.append([["oddiy", "toq", "oddiy"][i % 3], i < full])
	for i in int(k.beasts.eshak):
		line.append([["eshak_kulrang", "eshak_qongir"][i % 2], camels + i < full])
	for i in int(k.beasts.arava):
		line.append(["ot_jiyron", full > 0, true])
	if k.state == Karvon.State.TOWN:
		line = line.slice(0, 1)
	world.caravan.line_up(line)
	world.caravan.crew(crew())


## Who rides with the caravan now: [who, model], the leader first.
func crew() -> Array:
	var list: Array = [["sanjar", model("sanjar")]]
	for who: String in ["xolmat", "bahrom", "oytoldi", "salim"]:
		if k.flags.get(who):
			list.append([who, model(who)])
	for i in mini(k.guards, 4):
		list.append(["", ["qoriqchi", "qoriqchi_2"][i % 2]])
	return list


func model(who: String) -> String:
	return talk.people.get(who, {}).get("model", "savdogar")


# --- the queue --------------------------------------------------------------

func later(job: Callable) -> void:
	jobs.append(job)
	if not busy:
		_work()


func _work() -> void:
	busy = true
	set_fast(false)
	touch.release()
	var mine := _shift
	while not jobs.is_empty():
		await jobs.pop_front().call()
		if mine != _shift:
			return
	busy = false
	if k != null and k.state == Karvon.State.ROAD:
		muster()


func _forget_jobs() -> void:
	jobs.clear()
	busy = false
	_shift += 1


func _process(_delta: float) -> void:
	if intro != null:
		return
	world.riding = k != null and not busy and windows.is_empty() and k.state == Karvon.State.ROAD
	# The last word is said: back behind the caravan before it moves on
	if world.stage.open and not held and not windows.any(func(w: Screen) -> bool: return w.in_the_open):
		world.stage.clear()
	if world.riding:
		world.rider.top = trip.speed()
		trip.move(world.rider.place)
		var region := Land.region(k.world.map, world.rider.place + Vector2.from_angle(world.rider.heading) * 70.0)
		world.edge_storm = move_toward(world.edge_storm, 0.75 if region > int(k.flags.region) else 0.0, _delta * 0.5)
	Engine.time_scale = 4.0 if fast and world.riding else 1.0


func set_fast(on: bool) -> void:
	fast = on
	if on and k != null:
		k.flags.tez = true # found, no need to show it again
	hud.refresh()


# --- windows ----------------------------------------------------------------

func open(screen: Screen) -> Screen:
	Sound.play("interfeys/ui_qogoz" if screen is TalkScreen else "interfeys/ui_kigiz", 0.6)
	screen.z_index = windows.size() * 4 # a raised patch must not show through the next window
	for w in windows:
		w.visible = not screen.in_the_open # people talk in the open, not behind a stall
	windows.append(screen)
	glass.add_child(screen)
	screen.closed.connect(close.bind(screen))
	hud.visible = false
	return screen


func close(screen: Screen) -> void:
	windows.erase(screen)
	screen.queue_free()
	hud.visible = windows.is_empty() and k != null
	if hud.visible:
		hud.refresh()
	elif not windows.is_empty() and is_instance_valid(windows[-1]):
		for w in windows:
			w.visible = true
		windows[-1].refresh()


func _drop_windows() -> void:
	for w in windows:
		w.queue_free()
	windows.clear()


## Shows people talking and waits for the choice. Returns its number, -1 if
## the time ran out.
func ask(title: String, lines: Array, choices: Array = [], result: Array = [], seconds := 0.0) -> int:
	var shown := lines.filter(func(line: Dictionary) -> bool:
		return (not line.has("need") or k.flags.get(line.need)) and not (line.has("unless") and k.flags.get(line.unless)))
	var screen := TalkScreen.new(self, title, shown, choices, result, seconds)
	open(screen)
	var i: int = await screen.chosen
	close(screen)
	return i


func say(title: String, lines: Array, last := "") -> void:
	await ask(title, lines + ([{"who": "", "text": last}] if last != "" else []))


## What a choice brought: the text and the list of gains and losses.
func result(title: String, text: String, before: Dictionary, more: Array = []) -> void:
	await ask(title, more + [{"who": "", "text": text}], [], Tally.changes(k, before))


# --- towns ------------------------------------------------------------------

func arrive(id: String) -> void:
	var before := Tally.take(k)
	var led: String = k.guide.get("who", "")
	Road.enter(k, id)
	_stand_in_square()
	if led != "" and trip.led % 3 == 0: # not after every trip
		await say("", [{"who": led, "text": talk.guide[led].end}])
	trip.led += int(led != "")
	await tale.report(before)
	save()
	await town()


func town() -> void:
	open(TownScreen.new(self))


## From a window over the town back to the town itself.
func back_to_town() -> void:
	_drop_windows()
	town()


## Another quality means other meshes and shaders: the world is made anew.
func rebuild() -> void:
	_go_on = k != null
	save()
	var fresh: Node = (load("res://scenes/main.tscn") as PackedScene).instantiate()
	get_parent().add_child.call_deferred(fresh)
	queue_free()


func leave_game() -> void:
	jobs.clear()
	k = null
	menu()


## Out of the gate, towards the end of the road that was chosen on the map.
func ride_out(road: String) -> void:
	var line := Land.path(k.world.map, road, k.city)
	goal = Road.other_end(k, road)
	_drop_windows()
	var from := trip.leave(Land.point(line, 200.0))
	world.put(from, (Land.point(line, 260.0) - from).angle())
	hud.visible = true
	_take_road(road)
	muster()
	leader.follow()
	if Beasts.has_guide(k):
		hud.note(Loc.t("yolboshchi.oldinda"), "tuya")
		leader.says("start")
	save()


## The rope at the top shows this road, and others travel on it.
func _take_road(road: String) -> void:
	hud.start(road)
	world.traffic.start(Land.path(k.world.map, road, Road.other_end_of(k.world.map, road, goal)))


## The land behind a scene, when the caravan was moved over the map.
func stand_on_road(place: Vector2, way: float) -> void:
	world.put(place, way)
	muster()


func come_to_town() -> void:
	world.clock.day = k.day
	_stand_in_square()


## Only the first camels come to the square, the others wait at the inn.
func _stand_in_square() -> void:
	leader.follow()
	world.traffic.stop()
	world.enter(k.city)
	world.clock.time = Plan.all().places[k.city].hour # when the square is lit best
	muster()


# --- on the road ------------------------------------------------------------

func _day_over(out: Dictionary) -> void:
	later(func() -> void:
		await settle()
		for id: String in Story.open(k, out.zone):
			await tale.quest(id)
		if Beasts.has_guide(k) and k.state == Karvon.State.ROAD:
			leader.says("dry" if Land.zone(k.world.map, world.rider.place).get("dry", false) else "road")
		save())


## Whatever the rules have put before the caravan is dealt with, to the end.
func settle() -> void:
	var road := Encounter.new(self)
	while k.state != Karvon.State.TOWN and k.state != Karvon.State.ROAD:
		if k.state == Karvon.State.EVENT:
			await road.event()
		else:
			await road.bandits()
	if not k.trip.has("line"): # else the rules count the lost hours themselves
		trip.lose_time()


func _stopped(what: String) -> void:
	if what == "suv":
		hud.note(Loc.t("suv_yol_bermadi"), "suv", false)
	elif what == "chegara":
		hud.note(Loc.t("chegara"), "xavf", false)


# --- small things -----------------------------------------------------------

func place_name(id: String) -> String:
	return Loc.letters(data.map.places[id].name)


func _safe_area() -> void:
	var window := Vector2(DisplayServer.window_get_size())
	var area := DisplayServer.get_display_safe_area()
	if window.x > 0 and OS.has_feature("mobile"):
		var scale := get_viewport().get_visible_rect().size.x / window.x
		safe = Vector2(area.position.x, maxf(0.0, window.x - area.end.x)) * scale


func _notification(what: int) -> void:
	match what:
		NOTIFICATION_WM_GO_BACK_REQUEST:
			_back()
		NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_APPLICATION_FOCUS_OUT:
			if k != null and not busy:
				save()
		NOTIFICATION_WM_CLOSE_REQUEST:
			if k != null and not busy:
				save()
			get_tree().quit()


func _unhandled_key_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		_back()


func _back() -> void:
	if intro != null:
		intro.skipped = true
	elif not windows.is_empty():
		windows[-1].back()
	elif k != null and not busy:
		open(PauseScreen.new(self))
