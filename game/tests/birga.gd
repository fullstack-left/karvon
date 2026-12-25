extends SceneTree
## Several telephones: this process opens a room, two more come in by the wire
## (tests/birga_mehmon.gd). All three games are played to the end, one guest
## falls out and comes back, and what the guests have seen is compared.
##   godot --headless --path game -s tests/birga.gd

const Hand := preload("res://tests/hand.gd")

var bad := 0
var game: Game
var p: Party
var results := []
var guests := []


func _initialize() -> void:
	root.size = Vector2i(1280, 720)
	seed(11)
	game = load("res://scenes/main.tscn").instantiate()
	root.add_child(game)
	await process_frame
	var book := Party.rules()
	book.talon.seconds = 9
	book.poyga.gates = 2
	book.poyga.after = 4
	_letters()
	_late()
	await _alone()
	await _together()
	for pid: int in guests:
		OS.kill(pid)
	print("NATIJA: hammasi joyida" if bad == 0 else "XATO: %d ta" % bad)
	game.free()
	await create_timer(0.4).timeout
	quit(mini(bad, 1))


func _check(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		if bad < 20:
			print("XATO: ", what)


func _until(what: Callable, seconds: float) -> bool:
	var till := Time.get_ticks_msec() + int(seconds * 1000.0)
	while Time.get_ticks_msec() < till:
		if what.call():
			return true
		await process_frame
	return false


## Nothing that comes over the wire may hurt: rubbish is thrown away.
func _letters() -> void:
	for bytes: PackedByteArray in [PackedByteArray(), PackedByteArray([1, 2]), PackedByteArray([255, 255, 255, 255, 9, 9, 9, 9, 1, 2, 3]), var_to_bytes("x".repeat(20000))]:
		_check(Link.read(bytes) == null, "axlat xat o'qildi: %d bayt" % bytes.size())
	_check(Link.read(var_to_bytes(["salom", 1])) == ["salom", 1], "to'g'ri xat o'qilmadi")


## A wire that stops for a moment: the letters come late and all together. Nobody
## may be thrown over the field, and one's own man must not walk on alone.
func _late() -> void:
	for age: float in [0.0, 0.004, 0.07, 0.6]:
		var pace := Echo.pace(Vector2.ZERO, Vector2(4.2, 0.0), age).length()
		_check(pace <= 12.1, "kechikkan xatdan keyin %.0f m/s uchdi (%.3f s)" % [pace, age])
	_check(absf(Echo.pace(Vector2.ZERO, Vector2(0.3, 0.0), 1.0 / Arena.RATE).length() - 4.5) < 0.1, "oddiy yurish tezligi noto'g'ri")
	var alone := 0.0
	for i in 200: # two seconds without a letter
		alone += 4.5 * Echo.trust(i * 0.01) * 0.01
	_check(Echo.trust(0.1) == 1.0 and alone < 3.0, "aloqa uzilganda o'z odami %.1f m yolg'iz yurdi" % alone)


## With bots only: every kind of game goes from the start to a result.
func _alone() -> void:
	for mode: String in ["himoya", "talon", "poyga"]:
		await _open(mode, "yolg'iz")
		_check(p.may_start(), mode + ": yolg'iz boshlab bo'lmaydi")
		p.start()
		await process_frame
		_check(p.game_ != null and (game.windows[-1] is ArenaScreen or game.windows[-1] is RaceScreen), mode + ": oynasi ochilmadi")
		await _play(60.0)
		_check(results.size() == 1 and results[0].mode == mode, "%s: natija %s" % [mode, results])
		_check(p.game_ == null and not game.world.timeless and not game.riding_play and game.world.caravan.visible, mode + ": sahnadan nimadir qoldi")
		game.windows[-1].back()
		await process_frame


func _open(mode: String, how: String) -> void:
	game._drop_windows()
	await process_frame
	results = []
	game.open(PartyScreen.new(game))
	p = Party.now
	p.ended.connect(func(r: Dictionary) -> void: results.append(r))
	p.name_ = "Ega"
	_check(p.host(mode, how), "xona ochilmadi")


## The host's own hand, until there is a result.
func _play(seconds: float, then := Callable(), hold := Callable()) -> void:
	var till := Time.get_ticks_msec() + int(seconds * 1000.0)
	var n := results.size()
	var soon := Time.get_ticks_msec() + 9000
	while results.size() == n and Time.get_ticks_msec() < till:
		await process_frame
		var g := p.game_
		if g is Arena:
			if g.hero.enemy:
				g.stick = (g.hero.place - g.middle).normalized() if g.hero.laden else (g.middle - g.hero.place).limit_length(1.0)
			else:
				Hand.lead(g, 1, 0.016)
			if not g.versus and Time.get_ticks_msec() > soon and (not hold.is_valid() or not hold.call()):
				_check(g.wave >= 1, "to'lqin kelmadi")
				g.decide(false)
		elif g is Race and g.clock > 0.0:
			var to: Vector2 = g.spec.gates[mini(g.runners[g.my].gate + 1, g.last())]
			game.world.rider.steer = (to - game.world.rider.place).normalized()
		if then.is_valid():
			then.call()
	_check(results.size() > n, "%s: %d soniyada tugamadi" % [p.room.get("mode"), seconds])


func _guest(name: String, token: int, more: Array = []) -> void:
	var port: int = (p.link as Link.LanLink).used
	guests.append(OS.create_process(OS.get_executable_path(), ["--headless", "--path", ProjectSettings.globalize_path("res://"),
			"-s", "tests/birga_mehmon.gd", "--", name, str(port), str(token)] + more))


func _together() -> void:
	for name: String in ["Ali", "Vali"]:
		DirAccess.remove_absolute("user://mehmon_%s.json" % name)
	await _open("talon", "wifi")
	# One who looks round the street finds the room
	var eye := Finder.new()
	eye.seek()
	var seen := []
	eye.found.connect(func(r: Dictionary) -> void: seen.append(r))
	await _until(func() -> bool:
		eye.poll(0.05)
		return not seen.is_empty(), 6.0)
	eye.close()
	_check(not seen.is_empty() and seen[0].mode == "talon" and seen[0].port == p.link.used, "xona topilmadi: %s" % [seen])
	_guest("Ali", 71)
	_guest("Vali", 72)
	_check(await _until(func() -> bool: return p.may_start() and p.room.players.size() == 3, 40.0), "mehmonlar kelmadi: %s" % [p.room.get("players")])
	if p.room.players.size() < 3:
		return
	var sides: Array = p.room.players.map(func(q: Dictionary) -> int: return int(q.side))
	_check(sides.count(0) >= 1 and sides.count(1) >= 1, "hamma bir tarafda: %s" % [sides])
	p.start()
	await _play(60.0)
	_check(results.size() == 1 and results[0].has("a") and results[0].has("b"), "talon natijasi: %s" % [results])
	p.choose("himoya")
	await _ready_again()
	# In the middle of it one telephone dies and comes back
	var steps := [0]
	var begun := Time.get_ticks_msec()
	p.start()
	await _play(90.0, func() -> void:
		var g := p.game_ as Arena
		if g == null:
			return
		if steps[0] == 0 and g.wave >= 1 and Time.get_ticks_msec() - begun > 2500:
			steps[0] = 1
			OS.kill(guests[1])
		if steps[0] == 1 and p._gone.size() == 1:
			steps[0] = 2
			_check(g.men.values().any(func(f: Fighter) -> bool: return not f.led), "chiqqan o'yinchining o'rnini bot olmadi")
			_guest("Vali", 72)
		if steps[0] == 2 and p._gone.is_empty():
			steps[0] = 3
			_check(g.men.has(_id("Vali")) and g.men.values().all(func(f: Fighter) -> bool: return f.led), "qaytgan o'yinchi o'z o'rnini olmadi")
		for f: Fighter in g.ours: # nobody may lose before he is back
			f.hp = f.most, func() -> bool: return steps[0] < 3)
	_check(steps[0] == 3, "uzilish yoki qaytish sezilmadi: %d" % steps[0])
	p.choose("poyga")
	_check(await _until(func() -> bool: return p.may_start() and p.room.players.size() == 3, 40.0), "qaytgan mehmon kirmadi: %s" % [p.room.get("players")])
	p.start()
	await _play(90.0)
	_check(results[-1].mode == "poyga" and results[-1].list.size() == 4 and results[-1].list[0].time > 0.0, "poyga natijasi: %s" % [results[-1]])
	await create_timer(0.5).timeout
	game.windows[-1].back() # the host leaves: everybody is told
	_check(await _until(func() -> bool: return FileAccess.file_exists("user://mehmon_Ali.json") and FileAccess.file_exists("user://mehmon_Vali.json"), 12.0), "mehmonlar xona yopilganini bilmadi")
	var ali: Variant = JSON.parse_string(FileAccess.get_file_as_string("user://mehmon_Ali.json"))
	if not ali is Dictionary:
		return
	print("  Ali ko'rgani: ", ali.started, ", odam %d, %.0f m yurdi, eng katta farq %.1f m (2,5 metrdan uzoq %.2f s turdi), %d marta yaralandi" % [ali.men, ali.moved, ali.gap, ali.apart, ali.hits])
	_check(ali.started == ["talon", "talon", "himoya", "poyga"] and ali.ended.size() == 3, "Ali o'yinlarni ko'rmadi: %s, %d" % [ali.started, ali.ended.size()])
	_check(ali.men >= 6 and ali.moved > 3.0 and ali.gap < 6.5 and ali.apart < 0.6 and ali.waves >= 1, "Ali noto'g'ri ko'rdi: %s" % [ali])
	_check(ali.why == "birga.uzildi" and ali.rank >= 1, "Ali: %s, o'rni %d" % [ali.why, ali.rank])


func _ready_again() -> void:
	_check(await _until(func() -> bool: return p.may_start(), 15.0), "mehmonlar qayta tayyor bo'lmadi")


func _id(name: String) -> int:
	for q: Dictionary in p.room.players:
		if q.name == name:
			return int(q.id)
	return 0
