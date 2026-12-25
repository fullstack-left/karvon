extends SceneTree
## Two Links over the relay server (server/vositachi.py). Without a server it
## says so and is content: the server is not part of the game.
##   python3 server/vositachi.py 8099 & godot --headless --path game -s tests/vositachi.gd

const URL := "ws://127.0.0.1:8099"

var bad := 0


func _initialize() -> void:
	var host := Link.RelayLink.new()
	var log_ := []
	host.room.connect(func(c: String) -> void: log_.append(["kod", c]))
	host.refused.connect(func(why: String) -> void: log_.append(["yoq", why]))
	host.joined.connect(func(id: int) -> void: log_.append(["keldi", id]))
	host.left.connect(func(id: int) -> void: log_.append(["ketdi", id]))
	host.got.connect(func(from: int, what: Variant) -> void: log_.append([from, what]))
	host.open(URL)
	await _until([host], func() -> bool: return not log_.is_empty(), 3.0)
	if log_.is_empty() or log_[0][0] == "yoq":
		print("NATIJA: vositachi server yoqilmagan, sinov o'tkazib yuborildi")
		quit()
		return
	var code: String = log_[0][1]
	_check(code.length() == 5, "kod: " + code)
	var guests := []
	var heard := []
	for i in 2:
		var g := Link.RelayLink.new()
		heard.append([])
		g.joined.connect(func(id: int) -> void: heard[i].append(["men", id]))
		g.left.connect(func(id: int) -> void: heard[i].append(["ketdi", id]))
		g.got.connect(func(from: int, what: Variant) -> void: heard[i].append([from, what]))
		g.join(URL, " " + code.to_lower())
		guests.append(g)
	var all := [host] + guests
	await _until(all, func() -> bool: return guests.all(func(g: Link) -> bool: return g.me > 1) and log_.size() >= 3, 4.0)
	_check(guests[0].me == 2 and guests[1].me == 3, "raqamlar: %d, %d" % [guests[0].me, guests[1].me])
	guests[0].send(1, ["salom", 7])
	host.send(0, ["hammaga"])
	host.send(3, ["senga", Vector2(1, 2)])
	await _until(all, func() -> bool: return heard[1].size() >= 3 and log_.size() >= 4, 3.0)
	_check([2, ["salom", 7]] in log_, "ega eshitmadi: %s" % [log_])
	_check([1, ["hammaga"]] in heard[0] and [1, ["hammaga"]] in heard[1], "hamma eshitmadi")
	_check([1, ["senga", Vector2(1, 2)]] in heard[1] and not [1, ["senga", Vector2(1, 2)]] in heard[0], "bittasiga yozilgan xat")
	var stranger := Link.RelayLink.new()
	var why := []
	stranger.refused.connect(func(w: String) -> void: why.append(w))
	stranger.join(URL, "XXXXX")
	await _until([stranger], func() -> bool: return not why.is_empty(), 3.0)
	_check(why == ["topilmadi"], "begona kod: %s" % [why])
	guests[0].close()
	await _until(all, func() -> bool: return ["ketdi", 2] in log_, 3.0)
	_check(["ketdi", 2] in log_, "mehmon ketgani bilinmadi")
	host.close()
	await _until(all, func() -> bool: return ["ketdi", 1] in heard[1], 3.0)
	_check(["ketdi", 1] in heard[1], "ega ketgani bilinmadi")
	print("NATIJA: hammasi joyida" if bad == 0 else "XATO: %d ta" % bad)
	quit(mini(bad, 1))


func _check(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		print("XATO: ", what)


func _until(links: Array, what: Callable, seconds: float) -> void:
	var till := Time.get_ticks_msec() + int(seconds * 1000.0)
	while Time.get_ticks_msec() < till and not what.call():
		for l: Link in links:
			l.poll()
		await process_frame
