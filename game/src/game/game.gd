class_name Game
extends Node
## Holds one journey together: the rules (k), the land (world), the ride
## between them (trip) and the windows on top. Everything the player goes
## through is a job in a queue, one after the other, so two scenes can never
## talk at once. While a job or a window is open the world stands still.

const MENU_PLACE := Vector2(-560, 820)

static var _go_on := false # after the quality was changed: straight back into the journey

var data: Dictionary = Karvon.load_world()
var talk: Dictionary = Loc.read("res://data/talk.json")
var k: Karvon
var world: World
var trip: Journey
var hud: Hud
var sound: Sound
var at_fire := false
var held := false # a scene without words is being played
var riding_play := false # and one rides in it, see Play
var touch: Touch
var glass := CanvasLayer.new() # windows
var windows: Array[Screen] = []
var jobs: Array[Callable] = []
var busy := false
var _shift := 0 # a scene that was left half way must not hold up the next journey
var tale: Tale
var stops: Stops
var errands: Errands
var leader: Leader
var intro: Prologue # while it plays there is no journey yet
var goal := "" # the town chosen on the map
var fast := false # 4×, until the player presses it again
var safe := Vector2.ZERO # camera cut-outs left and right, in design pixels


func _init() -> void:
	Options.load_file()
	Options.speak(self)


func _ready() -> void:
	get_tree().set_auto_accept_quit(false)
	get_tree().quit_on_go_back = false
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
	world.rider.stopped_by.connect(func(what: String) -> void: stops.stopped(what))
	world.traffic.met.connect(func(kind: String) -> void: stops.passer(kind))
	world.wild.met.connect(func(kind: String) -> void: stops.wild(kind))
	world.birds.flew.connect(Sound.play.bind("tovush/qanot", 0.7))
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
	_begin(Karvon.new(data, seed_value if seed_value != 0 else randi(), true), {})
	later(func() -> void:
		at_home()
		await say("", talk.prologue["M.3"], Loc.t("boshi"))
		come_to_town())
	later(tale.scenes.bind(k.city))
	later(town)


func load_game(which := Save.FILE) -> bool:
	var saved := Save.read(data, which)
	if saved.is_empty():
		return false
	_begin(saved.k, saved.extra)
	if k.state == Karvon.State.TOWN:
		later(town)
	else:
		later(settle if not Outlaw.on(k) else stops.band.ride)
	return true


func _begin(journey: Karvon, extra: Dictionary) -> void:
	_drop_windows()
	_forget_jobs()
	k = journey
	goal = extra.get("goal", "")
	fast = false
	touch.release()
	trip = Journey.new(k, world.clock)
	tale = Tale.new(self, extra.get("told", []))
	stops = Stops.new(self)
	errands = Errands.new(self)
	world.spots.know(k)
	leader = Leader.new(self)
	world.rider.gallop = Outlaw.on(k)
	Stops.listen(self)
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


## The line behind Oqbosh and the people in the saddle, as the rules have them.
func muster() -> void:
	Crew.muster(self)


func crew() -> Array:
	return Crew.people(k, model)


func model(who: String) -> String:
	return talk.people.get(who, {}).get("model", "savdogar")


# --- the queue --------------------------------------------------------------

func later(job: Callable) -> void:
	jobs.append(job)
	if not busy:
		_work()


## 4× and a locked stick stay as the player left them, the clock waits by itself.
func _work() -> void:
	busy = true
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
	if riding_play:
		world.riding = true
		touch.asleep = false
		Engine.time_scale = 1.0
		return
	if world.riding:
		world.rider.top = trip.speed()
		trip.ride(world.rider.place, world.rider.heading)
		errands.look(world.rider.place)
		world.edge_storm = move_toward(world.edge_storm, 0.75 if trip.at_edge else 0.0, _delta * 0.5)
	touch.asleep = not world.riding
	Engine.time_scale = 4.0 if fast and world.riding else 1.0


func set_fast(on: bool) -> void:
	fast = on
	k.flags.tez = k.flags.get("tez", false) or on # found, no need to show it again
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
	await stops.look_round(id)
	if led != "" and trip.led % 3 == 0: # not after every trip
		await say("", [{"who": led, "text": talk.guide[led].end}])
	trip.led += int(led != "")
	await tale.report(await errands.report(before))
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
	world.know(k)
	world.traffic.start(Land.path(k.world.map, road, Road.other_end_of(k.world.map, road, goal)))
	if "samarqand" in k.world.map.roads[road].ends:
		world.settle_home(Story.home(k))


## The land behind a scene, when the caravan was moved over the map.
func stand_on_road(place: Vector2, way: float) -> void:
	world.put(place, way)
	muster()


## Before the father's caravanserai, where everything about it is said and paid.
func at_home() -> void:
	world.settle_home(Story.home(k))
	world.put(world.home.at(-1.5, -4.6), -PI / 2.0)
	world.clock.time = 60.0
	muster()
	world.stage.watch_home("uy_%d" % Story.home(k))


func come_to_town() -> void:
	world.clock.day = k.day
	_stand_in_square()


## Only the first camels come to the square, the others wait at the inn.
func _stand_in_square() -> void:
	leader.follow()
	touch.release()
	world.traffic.stop()
	world.enter(k.city)
	world.grow(k.city, Estate.inn_level(k, k.city))
	world.clock.time = Plan.all().places[k.city].hour # when the square is lit best
	muster()


# --- on the road ------------------------------------------------------------

func _day_over(out: Dictionary) -> void:
	later(func() -> void:
		await settle()
		await errands.report(Tally.take(k))
		await tale.night(out.zone)
		for id: String in Story.open(k, out.zone):
			await tale.quest(id)
		if Outlaw.on(k):
			await stops.band.evening()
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


# --- small things -----------------------------------------------------------

func place_name(id: String) -> String:
	return Loc.letters(Loc.t(k.flags.qala_nom) if k != null and Fort.at(k, id) and k.flags.has("qala_nom") else data.map.places[id].name)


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
