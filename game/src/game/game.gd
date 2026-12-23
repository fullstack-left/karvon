class_name Game
extends Node
## Holds one journey together: the rules (k), the land (world), the ride
## between them (trip) and the windows on top. Everything the player goes
## through is a job in a queue, one after the other, so two scenes can never
## talk at once. While a job or a window is open the world stands still.

const MENU_PLACE := Vector2(-560, 820)

var data: Dictionary = Karvon.load_world()
var talk: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/talk.json"))
var k: Karvon
var world: World
var trip: Journey
var hud: Hud
var touch: Touch
var glass := CanvasLayer.new() # windows
var windows: Array[Screen] = []
var jobs: Array[Callable] = []
var busy := false
var told: Array = [] # finished quests the player has read about
var goal := "" # the town chosen on the map
var fast := false
var safe := Vector2.ZERO # camera cut-outs left and right, in design pixels
var _camp := {} # camp lines already said


func _ready() -> void:
	get_tree().set_auto_accept_quit(false)
	get_tree().quit_on_go_back = false
	Options.load_file()
	world = World.new(data.map)
	add_child(world)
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
	menu()


# --- a journey begins, goes on, ends ----------------------------------------

func menu() -> void:
	_drop_windows()
	world.riding = false
	hud.visible = false
	touch.visible = false
	world.put(MENU_PLACE, 0.4)
	world.clock.time = 90.3 # the hour when the Seven Bandits stand like a camel
	world.look(world.ground.spot(MENU_PLACE - Vector2(0, 4.2)) + Vector3.UP * 1.25, Vector2(0.86, -0.12), 78.0)
	open(MenuScreen.new(self))


func new_game(seed_value := 0) -> void:
	var rng := RandomNumberGenerator.new()
	rng.randomize()
	_begin(Karvon.new(data, seed_value if seed_value != 0 else int(rng.randi()), true), {})
	later(func() -> void: await say("", talk.prologue["M.3"], Loc.t("boshi")))
	later(scenes.bind(k.city))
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
	jobs.clear()
	k = journey
	told = extra.get("told", [])
	goal = extra.get("goal", "")
	fast = false
	trip = Journey.new(k, world.clock)
	trip.found.connect(func(id: String) -> void: hud.note(Loc.t("topildi", {"joy": place_name(id)}), "xarita"))
	trip.came.connect(func(id: String) -> void: later(_at_place.bind(id)))
	trip.post_near.connect(func(id: String) -> void: later(_toll.bind(id)))
	trip.post_dodged.connect(func(_id: String, seen: bool) -> void:
		hud.note(Loc.t("post.tutildi" if seen else "post.otdi"), "tamga", not seen))
	trip.ferry_near.connect(func(id: String) -> void: later(_ferry.bind(id)))
	trip.at_gate.connect(func(id: String) -> void: later(arrive.bind(id)))
	trip.day_over.connect(_day_over)
	trip.closed.connect(func(_region: int) -> void: hud.note(Loc.t("yopiq_yer"), "xavf", false))
	world.rider.gate = trip.open_at
	world.clock.day = k.day
	muster()
	hud.visible = true
	touch.visible = true
	if k.state == Karvon.State.TOWN:
		_stand_at_gate()
	else:
		world.clock.time = extra.get("time", 10.0)
		trip.asked = extra.get("asked", false)
		world.put(extra.get("place", k.trip.get("pos", Vector2(900, 0))), extra.get("way", 0.0))
		trip.resume(world.rider.place)


func save() -> void:
	if k == null:
		return
	Save.write(k, {
		"place": world.rider.place, "way": world.rider.heading, "time": world.clock.time, "asked": trip.asked,
		"told": told, "goal": goal,
	})


## As many camels behind as the caravan has, with bales as it is loaded.
func muster() -> void:
	var n := k.camels - 1
	world.caravan.size_up(n, ceili(k.fullness() * n))


# --- the queue --------------------------------------------------------------

func later(job: Callable) -> void:
	jobs.append(job)
	if not busy:
		_work()


func _work() -> void:
	busy = true
	set_fast(false)
	touch.release()
	while not jobs.is_empty():
		await jobs.pop_front().call()
	busy = false
	if k != null and k.state == Karvon.State.ROAD:
		muster()


func _process(_delta: float) -> void:
	world.riding = k != null and not busy and windows.is_empty() and k.state == Karvon.State.ROAD
	if world.riding:
		world.rider.top = trip.speed()
		trip.move(world.rider.place)
		var region := Land.region(k.world.map, world.rider.place + Vector2.from_angle(world.rider.heading) * 70.0)
		world.edge_storm = move_toward(world.edge_storm, 0.75 if region > int(k.flags.region) else 0.0, _delta * 0.5)
	Engine.time_scale = 4.0 if fast and world.riding else 1.0


func set_fast(on: bool) -> void:
	fast = on
	hud.refresh()


# --- windows ----------------------------------------------------------------

func open(screen: Screen) -> Screen:
	screen.z_index = windows.size() * 4 # a raised patch must not show through the next window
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
	Road.enter(k, id)
	_stand_at_gate()
	await _tell_quests(before)
	save()
	await town()


func town() -> void:
	open(TownScreen.new(self))


## From a window over the town back to the town itself.
func back_to_town() -> void:
	_drop_windows()
	town()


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
	hud.start(road)
	muster()
	save()


func _stand_at_gate() -> void:
	var home: Vector2 = k.world.map.places[k.city].pos
	world.put(home + Vector2(0, -90), PI / 2.0)
	world.clock.time = 14.0


# --- on the road ------------------------------------------------------------

func _day_over(out: Dictionary) -> void:
	later(func() -> void:
		await settle()
		for id: String in Story.open(k, out.zone):
			await quest(id)
		save())


## Whatever the rules have put before the caravan is dealt with, to the end.
func settle() -> void:
	var road := Encounter.new(self)
	while k.state != Karvon.State.TOWN and k.state != Karvon.State.ROAD:
		if k.state == Karvon.State.EVENT:
			await road.event()
		else:
			await road.bandits()
	trip.lose_time()


func _at_place(id: String) -> void:
	var name := place_name(id)
	if k.world.map.wells.has(id):
		hud.note(Loc.t("suv_toldi", {"joy": name}), "suv")
	if k.asks.has(id) and k.day <= k.asks[id].until:
		await _village(id)
	await scenes(id)


func _village(id: String) -> void:
	var a: Dictionary = k.asks[id]
	var good: String = k.world.goods[a.good].name.to_lower()
	var n := mini(a.units, k.cargo[a.good])
	if n < 1:
		hud.note(Loc.t("ovul.soraydi", {"joy": place_name(id), "n": a.units, "mol": good, "narx": a.price}), "buyurtma")
		return
	var i := await ask(place_name(id), [{"who": "", "text": Loc.t("ovul.taklif", {"n": a.units, "mol": good, "narx": a.price})}], [
		{"text": Loc.t("ovul.sotaman", {"n": n, "jami": Loc.number(n * int(a.price))}), "kind": "", "hint": Loc.t("ovul.foyda", {"n": Loc.signed(n * int(a.price) - Market.cost_of(k, a.good, n))})},
		{"text": Loc.t("yoq_rahmat"), "kind": "TugmaKul"}])
	if i == 0:
		Deals.sell_to_village(k, id)


func _toll(id: String) -> void:
	var sum := Deals.toll(k)
	var caught: int = roundi((k.world.tamga.caught - k.world.skills.iztoparlik.dodge * k.skills.iztoparlik) * 100.0)
	var fine: int = roundi(k.cargo_value() * k.world.tamga.fine)
	var scene: bool = "1.2" in Story.open(k, id)
	var lines: Array = talk.quests["1.2"].say if scene else [{"who": "tamgachi", "text": Loc.t("post.soz", {"n": Loc.number(sum)})}]
	var i := await ask(place_name(id), lines, [
		{"text": Loc.t("post.tolayman", {"n": Loc.number(sum)}), "kind": "", "hint": Loc.t("post.qogoz", {"n": roundi(k.world.tamga.valid * (k.world.rep.receipt_longer if k.rank("hokim") >= 2 else 1.0))})},
		{"text": Loc.t("post.aylanaman"), "hint": Loc.t("post.xavf", {"p": caught, "n": Loc.number(fine)})}])
	var before := Tally.take(k)
	var end: String = ["tolash", "aylanish"][i]
	var text: String = k.world.story.quests["1.2"].ends[end].text if scene else Loc.t("post.muhr")
	if i == 0:
		Deals.pay_toll(k)
	elif not Deals.slip_past(k):
		text = Loc.t("post.tutildi")
	elif not scene:
		text = Loc.t("post.otdi")
	if scene:
		Story.start(k, "1.2")
		Story.finish(k, "1.2", end)
		told.append("1.2")
	await result(place_name(id), text, before, talk.quests["1.2"].ends[end].say if scene else [])


func _ferry(id: String) -> void:
	var fee := 0
	for road: String in k.world.map.roads:
		if k.world.map.roads[road].get("post") == id:
			fee = int(k.world.map.roads[road].get("fee", 0))
	var i := await ask(place_name(id), [{"who": "kemachi" if fee == 0 else "", "text": Loc.t("kema.tekin" if fee == 0 else "kema.haq", {"n": fee})}], [
		{"text": Loc.t("kema.otaman"), "kind": ""}, {"text": Loc.t("kema.yoq"), "kind": "TugmaKul"}])
	if i != 0:
		return
	Effects.pay(k, fee)
	var there := trip.other_bank(id, world.ground)
	world.put(there, (there - world.rider.place).angle())
	trip.pos = there


## The fire is lit: the rest of the day and the night go by.
func camp() -> void:
	if k.state != Karvon.State.ROAD or busy:
		return
	later(func() -> void:
		var clock := world.clock
		if clock.time < Clock.LIGHT:
			clock.time = Clock.LIGHT - 0.01
			clock.step(0.02) # the evening, with everything it brings
		var lines: Array = talk.camp.filter(func(line: Dictionary) -> bool:
			return (not line.has("need") or k.flags.get(line.need)) and not _camp.has(line.text))
		if lines.is_empty():
			_camp.clear()
			lines = talk.camp.filter(func(line: Dictionary) -> bool: return not line.has("need"))
		var line: Dictionary = lines[randi() % lines.size()]
		_camp[line.text] = true
		await say(Loc.t("gulxan"), [line])
		later(func() -> void:
			if k.state == Karvon.State.ROAD:
				clock.step(Clock.DAY - clock.time + 0.5)
				hud.note(Loc.t("tong", {"n": k.day}), "kun")
				save()))


func _stopped(what: String) -> void:
	if what == "suv":
		hud.note(Loc.t("suv_yol_bermadi"), "suv", false)
	elif what == "chegara":
		hud.note(Loc.t("chegara"), "xavf", false)


# --- the story --------------------------------------------------------------

## Every scene that can begin at this place now.
func scenes(place: String) -> void:
	for id: String in Story.open(k, place):
		if id != "1.2":
			await quest(id)


## Quests of this town the player can walk up to.
func people() -> Array:
	return Story.open(k, k.city)


## One quest from the first word to the last. A quest that costs money can be
## put off; everything else begins at once.
func quest(id: String) -> void:
	if not id in Story.open(k, k.world.story.quests[id].place):
		return
	var q: Dictionary = k.world.story.quests[id]
	var words: Dictionary = talk.quests[id]
	var title: String = q.title
	var dear: bool = q.get("need", {}).has("money") or q.get("need", {}).has("debt")
	if not dear:
		Story.start(k, id)
	if q.has("wait"):
		await say(title, words.say)
		hud.note(q.journal, "buyurtma")
		save()
		return
	var ends: Array = q.ends.keys().filter(func(e: String) -> bool: return not q.ends[e].get("hidden"))
	var choices: Array = []
	for e: String in ends:
		var w: Dictionary = words.ends[e]
		choices.append({
			"text": w.get("label", Loc.t("davom")), "hint": _odds(q.ends[e], w.get("hint", "")),
			"open": Effects.fits(k, q.ends[e].get("need", {})), "kind": "" if choices.is_empty() else "TugmaNil"})
	if dear:
		choices.append({"text": Loc.t("keyinroq"), "kind": "TugmaKul"})
	if choices.size() == 1 and not words.ends[ends[0]].has("label"):
		choices = []
	var i := await ask(title, words.say, choices)
	if i >= ends.size():
		return
	if dear:
		Story.start(k, id)
	var before := Tally.take(k)
	var picked: String = ends[maxi(i, 0)]
	var text := Story.finish(k, id, picked)
	var end: String = k.quests[id].end
	var more: Array = words.ends[picked].say if end == picked else words.ends[picked].say + words.ends[end].say
	told.append(id)
	await result(title, text, before, more)
	await settle_if_met()
	save()


## A scene may end with riders on the horizon.
func settle_if_met() -> void:
	if k.state in [Karvon.State.WARNING, Karvon.State.BANDITS, Karvon.State.EVENT]:
		await settle()


## Chances belong on the button, before the choice.
func _odds(end: Dictionary, hint: String) -> String:
	var chance := -1.0
	if end.has("p"):
		chance = Events.chance(k, end)
	elif end.has("fight"):
		chance = Bandits.duel_chance(k, int(end.fight))
	if chance < 0.0:
		return hint
	var odds := Loc.t("ehtimol", {"p": roundi(clampf(chance, 0.0, 1.0) * 100.0)})
	return odds if hint == "" else odds + ". " + hint


## Quests that ended by themselves: goods sold, an order filled, a day too late.
func _tell_quests(before: Dictionary) -> void:
	for id: String in k.quests:
		if not k.quests[id].done or id in told:
			continue
		told.append(id)
		var q: Dictionary = k.world.story.quests[id]
		var end: String = k.quests[id].end
		await result(q.title, q.ends[end].text, before, talk.quests[id].ends.get(end, {}).get("say", []))
		before = Tally.take(k)


## A window has changed something: tell what came of it.
func after(before: Dictionary) -> void:
	if k.quests.keys().any(func(id: String) -> bool: return k.quests[id].done and not id in told):
		later(_tell_quests.bind(before))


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
	if not windows.is_empty():
		windows[-1].back()
	elif k != null and not busy:
		open(PauseScreen.new(self))
