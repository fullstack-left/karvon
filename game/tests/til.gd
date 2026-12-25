extends SceneTree
## Three languages: slots and forms, every talk and event on the screen, the
## words of the ride, and changing the language in the middle of a journey.
##   godot --headless --path game -s tests/til.gd

const SIZE := Vector2i(1280, 720)

var bad := 0
var game: Game
var looked := 0


func _initialize() -> void:
	root.size = SIZE
	root.content_scale_size = SIZE
	root.content_scale_aspect = Window.CONTENT_SCALE_ASPECT_IGNORE
	_slots()
	Options.load_file()
	var before := Options.language
	game = load("res://scenes/main.tscn").instantiate()
	root.add_child(game)
	await process_frame
	game.new_game(3)
	game._drop_windows()
	game._forget_jobs()
	game.k.water = 3
	game.k.money = 12800
	game.k.camels = 12
	game.k.guards = 11
	game.k.flags.region = 3 # all twelve goods stand in the bazaar
	game.k.cargo.meva = 25
	game.k.cargo.chinni = 8
	game.k.paid.meva = 25 * 60
	game.k.paid.chinni = 8 * 310
	game.hud.start("shoh_yoli")
	game.hud.visible = true
	for name: String in ["ru", "en", "uz"]:
		Options.choose_language(game, name)
		await process_frame
		_ride(name)
		await _talks(name)
		await _screens()
	var fresh := Karvon.load_world()
	_check(str(game.data) == str(fresh), "o'zbekchaga qaytganda ma'lumot asliday emas")
	_check(game.k.world == game.data, "safar boshqa ma'lumotdan o'qiyapti")
	Options.language = before
	Options.save_file()
	print("%d ta matn ekranda ko'rildi" % looked)
	print("NATIJA: hammasi joyida" if bad == 0 else "XATO: %d ta" % bad)
	game.free()
	await create_timer(1.0).timeout
	quit(mini(bad, 1))


func _check(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		if bad < 40:
			print("XATO: ", what)


func _same(got: String, want: String) -> void:
	_check(got == want, "\"%s\" emas, \"%s\"" % [want, got])


func _slots() -> void:
	Loc.use("ru")
	for pair: Array in [[1, "1 день"], [3, "3 дня"], [5, "5 дней"], [11, "11 дней"], [21, "21 день"], [112, "112 дней"], ["1 002", "1 002 дня"]]:
		_same(Loc.fill("{n} {n|день|дня|дней}", {"n": pair[0]}), pair[1])
	_same(Loc.fill("{shahar:da} пир. Иди {shahar:ga}. {shahar:da}!", {"shahar": "Бухара"}), "В Бухаре пир. Иди в Бухару. В Бухаре!")
	_same(Loc.fill("{shahar:da}", {"shahar": "Кармана"}), "Кармана")
	_same(Loc.fill("{n} {mol:ning} {yoq}", {"n": 4, "mol": "соль"}), "4 соли {yoq}")
	_same(Loc.number(14800), "14 800")
	Loc.use("en")
	_same(Loc.fill("{n} {n|day|days}, {k} {k|day|days}", {"n": 1, "k": "-2"}), "1 day, -2 days")
	_same(Loc.number(-1234567), "−1,234,567")
	_same(Loc.letters("don't"), "don’t")
	Loc.use("uz")
	_same(Loc.t("bozor.shaharda", {"shahar": "Buxoro"}), "Buxoroda")
	_same(Loc.letters("yo'l, ma'no"), "yoʻl, maʼno")


## The flags of the rope and the tasks of the plays stand alone, no box makes room for them.
func _ride(name: String) -> void:
	for l: Label in game.hud.find_children("*", "Label", true, false):
		var host := l.get_parent_control()
		if not host is Container and host != game.hud:
			_check(l.get_minimum_size().x <= host.size.x - 6.0, "%s: \"%s\" belgisiga sig'maydi: %d / %d" % [name, l.text, l.get_minimum_size().x, host.size.x])
			looked += 1
	var keys: Dictionary = Loc.read("res://data/ui.json").uz
	for key: String in keys:
		if key.begins_with("oyin."):
			var strip := Kit.label(Loc.t(key), "NomQora")
			game.hud.add_child(strip)
			_check(strip.get_minimum_size().x <= SIZE.x - 90.0, "%s: ekranga sig'maydi: %s" % [name, strip.text])
			strip.free()


func _talks(name: String) -> void:
	for id: String in game.talk.quests:
		var quest: Dictionary = game.talk.quests[id]
		var options: Array = quest.ends.values().filter(func(e: Dictionary) -> bool: return e.has("label")).map(func(e: Dictionary) -> Dictionary:
			return {"text": e.label, "hint": e.get("hint", ""), "open": true})
		var says: Array = quest.say.duplicate()
		for e: Dictionary in quest.ends.values():
			says.append_array(e.get("say", []))
		says.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.text.length() < b.text.length())
		await _show("%s, %s" % [name, id], game.data.story.quests[id].title, says.slice(-1), options)
	for id: String in game.data.event_list:
		var e: Dictionary = game.data.event_list[id]
		await _show("%s, %s" % [name, id], e.name, [{"who": "", "text": e.text}], e.get("choices", []).map(func(c: Dictionary) -> Dictionary:
			return {"text": c.text, "hint": Loc.t("ehtimol", {"p": 70}), "open": true}))


func _show(where: String, title: String, said: Array, options: Array) -> void:
	var window := TalkScreen.new(game, title, said, options)
	game.glass.add_child(window)
	window._shown = 1e6
	window.refresh()
	await process_frame
	look(where, window)
	_check(window._text.get_line_count() <= 3, "%s: %d qator: %s" % [where, window._text.get_line_count(), window._text.text])
	window.free()


func _screens() -> void:
	var list: Array = [MenuScreen.new(game), OptionsScreen.new(game), CreditsScreen.new(game), JournalScreen.new(game), PauseScreen.new(game),
		MarketScreen.new(game), InnScreen.new(game), CaravanScreen.new(game), TownScreen.new(game)]
	for good: String in game.k.open_goods():
		list.append(DealScreen.new(game, good, "ol"))
		list.append(GoodScreen.new(game, good))
	game.k.title = 2
	game.k.shops = {"samarqand": {"level": 2, "stock": 88.0, "raw": 0}, "buxoro": {"level": 1, "stock": 14.0, "raw": 0}}
	for i in MulkScreen.TABS.size():
		list.append(MulkScreen.new(game))
	list.append(StoreScreen.new(game))
	for half in 2: # every kind once on the board and once taken
		list.append(BoardScreen.new(game))
	var every := {}
	for id: String in game.k.world.map.places:
		game.k.places[id] = true
	for i in 60:
		game.k.board = {}
		Board.arrive(game.k)
		for job: Dictionary in Board.offers(game.k):
			job.until = game.k.day + 24
			every[job.kind] = job
	var half: Array = every.values()
	_check(half.size() == 6, "taxtada hamma tur yo'q")
	for window: Screen in list:
		if window is MulkScreen:
			MulkScreen.tab = (MulkScreen.tab + 1) % MulkScreen.TABS.size()
		if window is BoardScreen:
			game.k.board.samarqand.list = half.slice(0, 3)
			game.k.jobs = half.slice(3)
			half = half.slice(3) + half.slice(0, 3)
		game.open(window)
		await process_frame
		if window is MenuScreen:
			window._time = 9.0
			window._process(0.0)
		look("%s, %s" % [Loc.language, window.get_script().get_global_name()], window)
		game._drop_windows()
	await _second()
	await _fort()
	await _den()
	await _party()
	var map := MapScreen.new(game)
	game.open(map)
	for town: String in ["buxoro", "shahrisabz", "xiva", "rustam_saroyi", "nurota"]:
		map.choose(town)
		await process_frame
		await process_frame
		look("%s, xarita, %s" % [Loc.language, town], map)
	game._drop_windows()


## The caravan that goes by itself: before it is sent, on its way, and robbed.
func _second() -> void:
	var k := game.k
	var before := [k.title, k.inns, k.money]
	k.title = 3
	k.money = 64200
	k.inns = {"samarqand": {"level": 3, "purse": 90, "store": {}, "paid": {}}, "toshkent": {"level": 1, "purse": 0, "store": {}, "paid": {}}}
	for i in 3:
		if i == 1:
			_check(Second.start(k, "davron", "toshkent", 40000), "ikkinchi karvon yo'lga chiqmadi")
			k.second.purse = 12400
			k.second.rounds = 11
		elif i == 2:
			k.second.robbed = 1
		MulkScreen.tab = 1
		game.open(MulkScreen.new(game))
		await process_frame
		look("%s, ikkinchi karvon %d" % [Loc.language, i], game.windows[-1])
		game._drop_windows()
	k.second = {}
	k.title = before[0]
	k.inns = before[1]
	k.money = before[2]


## Every step of the fort with much of everything.
func _fort() -> void:
	var k := game.k
	var before := [k.title, k.money]
	k.title = 4
	k.money = 900000
	k.flags.qala_hujjat = true
	for site: String in k.world.qala.sites:
		k.fort = {}
		Fort.found(k, site)
		while k.fort.step < 5:
			Fort.grow(k)
			k.fort.people = int(Fort.step(k).homes)
			for job: String in k.world.qala.jobs:
				Fort.build(k, job)
			k.fort.purse = 12840.0
			k.fort.store = {"gilam": 88.0, "polat": 44.0, "sopol": 70.0}
			for page in 2:
				QalaScreen.page = page
				game.open(QalaScreen.new(game))
				await process_frame
				look("%s, %s %d-qadam, %d-bet" % [Loc.language, site, k.fort.step, page], game.windows[-1])
				game._drop_windows()
		if site == "qala_bog":
			for nom: String in ["qala.nom_yulduz", "qala.nom_rustam", "qala.nom_oqbosh"]:
				k.flags.qala_nom = nom
				game.open(QalaStore.new(game))
				await process_frame
				look("%s, qal'a ombori" % Loc.language, game.windows[-1])
				game._drop_windows()
	k.fort = {}
	k.flags.erase("qala_nom")
	k.flags.erase("qala_hujjat")
	k.title = before[0]
	k.money = before[1]
	game.world.forts.know(k)
	game.world.unlook()


## Suho's den, at every step, at home and away.
func _den() -> void:
	var mine := game.k
	var k := Outlaw.begin(game.data, 5)
	game.k = k
	k.money = 128400
	k.outlaw.merge({"loyalty": 100.0, "fear": 100.0, "hunt": 88.0}, true)
	k.guards = 34
	for good: String in k.cargo:
		k.cargo[good] = 9
	for den in range(1, 5):
		k.outlaw.den = den
		k.outlaw.tips = Outlaw.book(k).kinds.keys().map(func(kind: String) -> Dictionary: return Outlaw._tip(k, kind))
		if den == 4:
			Outlaw.choose(k, k.outlaw.tips[1])
		for page in 3:
			for away: bool in [false, true] if den == 4 else [false]:
				DenScreen.page = page
				game.open(DenScreen.new(game, away))
				await process_frame
				look("%s, uya %d, %d-bet" % [Loc.language, den, page], game.windows[-1])
				game._drop_windows()
	game.k = mine
	game.world.unlook()


## The door, the room and every result of playing together.
func _party() -> void:
	var mine := game.k
	game.k = null
	Party.rules().server = "wss://uzoq"
	var s := PartyScreen.new(game)
	game.open(s)
	await process_frame
	s._said = Loc.t("birga.versiya")
	s._rooms = {"a": {"room": {"address": "10.0.0.1", "port": 1, "name": "WWWWWWWWWWWWWW", "mode": "talon", "count": 3, "most": 8}, "seen": 1 << 40}}
	s.refresh()
	await process_frame
	look("%s, birga eshigi" % Loc.language, s)
	var p := Party.now
	for mode: String in ["himoya", "talon", "poyga"]:
		p.host(mode, "yolg'iz")
		p.code = "ABCDE"
		for i in p.most() - 1:
			p.room.players.append({"id": i + 2, "name": "Wwwwwwwwwwwwww", "side": i % 2, "ready": i % 3 == 0})
		for guest: bool in [false, true]:
			p.link = Link.new() if guest else null
			s._last = {"himoya": {"mode": "himoya", "wave": 12, "beaten": 148}, "talon": {"mode": "talon", "a": 5, "b": 3, "left": [0.0, 20.0], "a_ids": [1], "b_ids": [2]},
					"poyga": {"mode": "poyga", "list": range(8).map(func(i: int) -> Dictionary: return {"id": i, "name": "Wwwwwwwwwwwwww", "time": 128.4 if i < 5 else -1.0, "rank": i + 1})}}[mode]
			s.refresh()
			await process_frame
			look("%s, xona %s" % [Loc.language, mode], s)
	p.link = null
	Party.rules().server = ""
	game._drop_windows()
	await process_frame
	game.k = mine


## Nothing leaves the screen, and no word is wider than what it is written on.
func look(where: String, top: Control) -> void:
	for node: Node in top.find_children("*", "Control", true, false):
		var c := node as Control
		if c is ScrollContainer and c.is_visible_in_tree():
			_check(c.global_position.x >= -1.0 and c.get_global_rect().end.x <= SIZE.x + 1.0, "%s: ro'yxat ekrandan chiqib ketdi: %s" % [where, c.get_global_rect()])
		if not (c is Label or c is Button) or not c.is_visible_in_tree() or c.size.x <= 1.0:
			continue
		looked += 1
		var inside := false
		var up := c.get_parent()
		while up is Control:
			inside = inside or up is ScrollContainer
			up = up.get_parent()
		var r := c.get_global_rect()
		_check(inside or (r.position.x >= -1.0 and r.end.x <= SIZE.x + 1.0 and r.position.y >= -1.0 and r.end.y <= SIZE.y + 1.0),
				"%s: ekrandan chiqib ketdi \"%s\" %s" % [where, c.text, r])
		var host := c.get_parent()
		while host is Container and host != top and not host is PanelContainer:
			host = host.get_parent()
		if host is Button:
			_check(r.end.x <= host.get_global_rect().end.x + 1.0, "%s: tugmadan chiqib ketdi \"%s\"" % [where, c.text])
