extends SceneTree
## The scenes one plays: a hand that can do it wins, a hand that cannot is not
## stuck, the button at the side always leads out, and the caravan stands
## afterwards where it stood, at the same hour.
##   godot --headless --path game -s tests/plays.gd

const ALL := ["kurash", "devor", "yulduz", "iz", "qongiroq", "oq_ot", "ombor", "qoy", "razvedka"]

var bad := 0
var game: Game


func _initialize() -> void:
	root.size = Vector2i(1280, 720)
	root.content_scale_size = Vector2i(1280, 720)
	root.content_scale_aspect = Window.CONTENT_SCALE_ASPECT_IGNORE
	Save.erase()
	seed(9)
	game = load("res://scenes/main.tscn").instantiate()
	root.add_child(game)
	await process_frame
	game.new_game(5)
	game._drop_windows()
	game._forget_jobs()
	game.k.flags.region = 2
	game.k.city = "samarqand"
	game.ride_out("shoh_yoli")
	var line := Land.path(game.k.world.map, "shoh_yoli", "samarqand")
	game.world.put(Land.point(line, 480.0), 2.9)
	game.world.clock.time = 33.0
	for what: String in ALL:
		for hand: String in ["usta", "yomon", "otkaz"]:
			await _one(what, hand)
	for men: int in [0, 6]:
		game.k.trip.lurk = men
		for hand: String in ["usta", "yomon"]:
			await _one("razvedka", hand)
	await _quests()
	Save.erase()
	print("NATIJA: hammasi joyida" if bad == 0 else "XATO: %d ta" % bad)
	game.free()
	await create_timer(0.4).timeout
	quit(mini(bad, 1))


func _check(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		print("XATO: ", what)


func _one(what: String, hand: String) -> void:
	var name := "%s, %s" % [what, hand]
	var place := game.world.rider.place
	var hour := game.world.clock.time
	var nodes := game.world.get_child_count()
	game.busy = true
	var out := [""]
	var go := func() -> void: out[0] = await Play.run(game, what)
	go.call()
	var time := 0.0
	for i in 40000:
		if out[0] != "":
			break
		if not game.windows.is_empty() and game.windows[-1] is Play:
			var p: Play = game.windows[-1]
			if hand == "otkaz":
				p.back()
			else:
				call("_" + what, p, hand == "usta", i)
				time += 0.05
				if p.is_inside_tree() and not p._ended:
					p._process(0.05)
					if game.riding_play:
						game.world._process(0.05)
					elif game.world.stage.open:
						game.world.stage._process(0.05)
		if i % 20 == 0 or hand == "otkaz":
			await process_frame
	game.busy = false
	_check(out[0] != "", name + ": tugamadi")
	_check(hand != "yomon" or what != "ombor" or out[0] == Play.BAD, name + ": qorovul ko'rmadi")
	_check(hand != "usta" or out[0] == Play.GOOD, name + ": usta ham yuta olmadi")
	_check(hand != "usta" or time < 100.0, name + ": %.0f soniya, juda uzoq" % time)
	_check(game.world.rider.place.distance_to(place) < 0.5, name + ": karvon boshqa joyda qoldi")
	_check(absf(game.world.clock.time - hour) < 0.01, name + ": o'yin vaqti o'zgardi")
	_check(not game.held and not game.riding_play and not game.world.timeless and game.world.caravan.visible and game.windows.is_empty() and not game.world.stage.open, name + ": sahnadan nimadir qoldi")
	await process_frame
	await process_frame
	game.busy = true
	_check(game.world.get_child_count() <= nodes, name + ": %d ta tugun ortiqcha" % (game.world.get_child_count() - nodes))
	game.busy = false
	game.world.rider.put(place, 2.9)
	game.world.clock.time = hour


# --- hands -------------------------------------------------------------------

func _kurash(p: WrestlePlay, good: bool, _i: int) -> void:
	if p._open and (absf(p._size - WrestlePlay.GOLD) < 14.0 if good else p._size < 250.0):
		p.press()


func _devor(p: WallPlay, good: bool, i: int) -> void:
	if good:
		var x := clampf(p._aim.x + 0.12, -9.0, p.goal().x)
		p.hold(Vector2(x, 2.0))
		if x >= p.goal().x - 0.01 and absf(p._eye - p._aim.x) < 4.0:
			p.press(p.goal())
	elif i < 1500: # he presses everything but the right one, then gives up
		var s: Array = p._spots[1 + i / 30 % (p._spots.size() - 1)]
		p.press(Vector2(s[1], s[2]))
		_check(not p._found, "boshqa o'yma ham to'g'ri deb olindi: %s" % [s])
	else:
		p.back()


func _yulduz(p: StarPlay, good: bool, i: int) -> void:
	if not good:
		p.press(Vector2(640, 300))
		if i > 600:
			p.back()
		return
	var to := p.at("megrez" if p._step < 2 else "temirqoziq")
	if to == Vector2.INF:
		p.turn(Vector2(-60, 30))
	elif to.distance_to(p.size / 2.0) > 60.0 and p._step != 1:
		p.turn((p.size / 2.0 - to).limit_length(80.0))
	elif p._step == 1:
		p.press(p.at("merak"))
		p.press(p.at("dubhe"))
	elif p._step == 2:
		p.press(p.at("temirqoziq"))


func _iz(p: TrackPlay, good: bool, _i: int) -> void:
	var here := game.world.rider.place
	if good:
		game.world.rider.steer = here.direction_to(Land.point(p._line, Land.nearest(p._line, here).along + 9.0)) * 0.7
	else:
		game.world.rider.steer = Vector2.ZERO


## Odd rounds with men behind the hill, even ones without; the clumsy hand rides
## straight at them, or nowhere.
func _razvedka(p: ScoutPlay, good: bool, _i: int) -> void:
	var here := game.world.rider.place
	if good:
		game.world.rider.steer = here.direction_to(p.hill) * (1.0 if p._seen <= 0.0 else 0.0)
	else:
		game.world.rider.steer = here.direction_to(p.den) if p.den != Vector2.INF and p._left < 40.0 else Vector2.ZERO
	game.k.trip.erase("noticed")


func _qongiroq(p: BellPlay, good: bool, i: int) -> void:
	game.world.rider.steer = game.world.rider.place.direction_to(p._spots[p._now]) * 0.7 if good else Vector2.ZERO
	if not good and i > 900:
		p.back()


func _oq_ot(p: HorsePlay, good: bool, _i: int) -> void:
	p._hold.toggle_mode = true
	p._hold.set_pressed_no_signal(not good or not p._looks)


func _qoy(p: SheepPlay, good: bool, i: int) -> void:
	var rider := game.world.rider
	if not good:
		rider.steer = Vector2.ZERO
		if i > 900:
			p.back()
		return
	for s: Dictionary in p._sheep:
		if s.home:
			continue
		# round it in a bow, wide enough not to frighten it, then at it with the fold behind
		var out: Vector2 = p._fold.direction_to(s.at)
		var side: Vector2 = rider.place - s.at
		var off := side.angle_to(out)
		var to: Vector2 = s.at
		if absf(off) > 0.35 and side.length() > 5.0:
			to = s.at + side.normalized().rotated(clampf(off, -0.7, 0.7)) * 14.0
		rider.steer = rider.place.direction_to(to) * (0.8 if side.length() > 4.5 else 0.0)
		return


func _ombor(p: StorePlay, good: bool, _i: int) -> void:
	if p._runs or p._to >= StorePlay.HEAPS.size():
		return
	var here: float = StorePlay.HEAPS[p._to]
	if good:
		if p._stop > 0.0: # he listens and may turn: wait
			return
		# only when he is behind the watchman all the way, even if that one stops the next moment
		var goal: float = StorePlay.CHEST if p._to == StorePlay.HEAPS.size() - 1 else StorePlay.HEAPS[p._to + 1]
		var late: float = (p._gx - goal) * -p._way
		if (p._gx - here) * p._way > StorePlay.HEEL + 0.6 and late < -StorePlay.HEEL - 0.1 or (here - p._gx) * p._way > StorePlay.SIGHT + 4.4:
			p.run_on()
	elif p.sees(here + 1.2):
		p.run_on()


# --- in their quests ----------------------------------------------------------

## Every "play" of data/story.json exists, a lost one leads on or waits.
func _quests() -> void:
	var seen := {}
	for id: String in game.data.story.quests:
		var q: Dictionary = game.data.story.quests[id]
		var parts: Array = q.ends.values() + ([q.night] if q.has("night") else [])
		for e: Dictionary in parts:
			if e.has("play"):
				seen[e.play] = true
				_check(e.play in ALL, "%s: bunday o'yin yo'q: %s" % [id, e.play])
				for where: String in ["else", "win"]:
					_check(not e.has(where) or q.ends.has(e[where]), "%s: \"%s\" oxiri yo'q" % [id, where])
	for what: String in ALL.filter(func(w: String) -> bool: return w != "razvedka"): # that one hangs from the rope
		_check(seen.has(what), "hech bir topshiriqda yo'q: " + what)
	var k := game.k
	for end: String in ["topdi", "kech"]:
		k.quests.erase("2.7")
		k.quests["2.6"] = {"done": true, "end": "jarima", "have": 0, "until": 0}
		game.later(game.tale.quest.bind("2.7"))
		for i in 6000:
			await process_frame
			if game.windows.is_empty():
				if not game.busy:
					break
			elif game.windows[-1] is Play:
				if end == "topdi":
					game.windows[-1].end(Play.GOOD)
				else:
					game.windows[-1].back()
			elif game.windows[-1] is TalkScreen:
				var t: TalkScreen = game.windows[-1]
				if t.at < t.lines.size() - 1 or t.choices.is_empty():
					t._next()
				else:
					t._choose(0)
		_check(k.quests.get("2.7", {}).get("end", "") == end, "2.7: %s o'rniga %s" % [end, k.quests.get("2.7")])
