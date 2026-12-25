class_name PartyScreen
extends Screen
## Playing together: first how and with whom, then the room where everybody
## waits, and after a game who was the best. The room itself is in net/party.gd.

var _finder: Finder # looks for rooms while none is chosen
var _rooms := {} # address -> {room, seen}
var _list: VBoxContainer
var _said := ""
var _last := {} # the result of the last game
var _joining := false


func _init(owner_game: Game) -> void:
	super(owner_game)
	Party.open(game)
	_listen()


func _listen() -> void:
	var p := Party.now
	p.changed.connect(refresh)
	p.started.connect(_play)
	p.ended.connect(func(result: Dictionary) -> void:
		_last = result
		_shut_games()
		refresh())
	p.closed_.connect(func(why: String) -> void:
		_said = Loc.t(why)
		_joining = false
		_shut_games()
		refresh())


## The game itself has its own window over this one.
func _play() -> void:
	_last = {}
	_shut_games()
	var g := Party.now.game_
	game.open(ArenaScreen.new(game, g) if g is Arena else RaceScreen.new(game, g))


func _shut_games() -> void:
	for w in game.windows.duplicate():
		if w is ArenaScreen or w is RaceScreen or w is ConfirmScreen:
			game.close(w)
	game.hud.visible = false


func _exit_tree() -> void:
	if _finder:
		_finder.close()
	if Party.now and Party.now.game == game:
		Party.now.leave()


func back() -> void:
	if not Party.now.room.is_empty() or _joining:
		Party.now.leave()
		Party.open(game)
		_listen()
		_last = {}
		_joining = false
		_said = ""
		refresh()
	else:
		game.menu()


func _build() -> void:
	_list = null
	if _joining and Party.now.room.is_empty():
		_wait()
	elif Party.now.room.is_empty():
		_door()
	else:
		_room()


# --- at the door ----------------------------------------------------------------------

func _door() -> void:
	var near := not OS.has_feature("web") # a browser may not knock at the neighbours' doors
	if _finder == null and near:
		_finder = Finder.new()
		_finder.seek()
		_finder.found.connect(func(r: Dictionary) -> void:
			var key := "%s:%d" % [r.address if r.address != "127.0.0.1" else "", r.port]
			var fresh: bool = not _rooms.has(key) or _rooms[key].room.count != r.count
			_rooms[key] = {"room": r, "seen": Time.get_ticks_msec()}
			if fresh:
				_show_rooms())
	var modes := Kit.column([Kit.label(Loc.t("birga.ochish"), "NomQora")], 10)
	var book := Party.now.rules()
	for mode: String in book.modes:
		var pocket := PanelContainer.new()
		pocket.add_theme_stylebox_override("panel", Kit.pocket())
		pocket.add_child(Kit.picture(book.modes[mode].picture, 84))
		pocket.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		var words := Kit.column([Kit.label(Loc.t("birga." + mode), "NomQora"), Kit.small(Kit.para(Loc.t("birga.%s_izoh" % mode), "IzohQora"), 20)], 0)
		var alone := Kit.small(Kit.button(Loc.t("birga.botlar"), "TugmaKul", _host.bind(mode, "yolg'iz"), "", 58), 21)
		var wifi := Kit.small(Kit.button(Loc.t("birga.wifi"), "", _host.bind(mode, "wifi"), "", 58), 21)
		var ways := [wifi] if near else []
		if str(book.server) != "":
			ways.append(Kit.small(Kit.button(Loc.t("birga.internet"), "TugmaNil", _host.bind(mode, str(book.server)), "", 58), 21))
		var row := Kit.column(ways + [alone], 6)
		row.custom_minimum_size.x = 196
		modes.add_child(HSeparator.new())
		modes.add_child(Kit.row([pocket, Kit.wide(words), row], 12))
	_list = Kit.column([], 8)
	var name := _field(Party.now.name_, Loc.t("birga.ism"), func(text: String) -> void:
		Options.player = text.strip_edges().left(14)
		Party.now.name_ = Options.player if Options.player != "" else Loc.t("birga.ism_yoq")
		Options.save_file())
	var side := [Kit.row([Kit.label(Loc.t("birga.ism"), "NomQora"), Kit.wide(name)], 12), HSeparator.new()]
	if near:
		side += [Kit.label(Loc.t("birga.yaqinda"), "NomQora"), _list]
	else:
		side.append(Kit.small(Kit.para(Loc.t("birga.brauzer"), "IzohQora"), 21))
	if str(book.server) != "":
		var code := _field("", Loc.t("birga.kod"), Callable())
		side.append(HSeparator.new())
		side.append(Kit.row([Kit.wide(code), Kit.button(Loc.t("birga.kirish"), "TugmaNil", func() -> void: _enter(Party.now.join_code.bind(str(book.server), code.text)), "", 62)], 10))
	if near:
		_by_hand(side, _field("", Loc.t("birga.manzil"), Callable()))
	if _said != "":
		var why := Kit.para(_said, "NomQora")
		why.add_theme_color_override("font_color", Kit.RED)
		side.push_front(why)
	frame(Loc.t("birga.nom"), Kit.row([
		Kit.wide(Kit.panel("PanelOq", Kit.scroll(Kit.margins(modes, 4, 0, 10, 0))), 1.35),
		Kit.wide(Kit.panel("PanelOq", Kit.scroll(Kit.margins(Kit.column(side, 10), 4, 0, 10, 0))))], 14))
	_show_rooms()


## For a Wi-Fi that hides its people from each other.
func _by_hand(side: Array, address: LineEdit) -> void:
	side.append(HSeparator.new())
	side.append(Kit.small(Kit.para(Loc.t("birga.manzil_izoh"), "IzohQora"), 19))
	side.append(Kit.row([Kit.wide(address), Kit.button(Loc.t("birga.kirish"), "TugmaKul", func() -> void:
		if address.text.strip_edges().is_valid_ip_address():
			_enter(Party.now.join.bind(address.text.strip_edges(), Link.LanLink.PORT))
		else:
			_said = Loc.t("birga.manzil_xato")
			refresh(), "", 62)], 10))


func _field(text: String, hint: String, change: Callable) -> LineEdit:
	var f := LineEdit.new()
	f.text = text
	f.placeholder_text = hint
	f.max_length = 40
	f.custom_minimum_size.y = 62
	for state: String in ["normal", "focus"]:
		f.add_theme_stylebox_override(state, Kit.pocket())
	f.add_theme_color_override("font_color", Kit.DARK)
	f.add_theme_color_override("caret_color", Kit.RED)
	f.add_theme_color_override("font_placeholder_color", Color(Kit.DARK, 0.45))
	f.add_theme_font_size_override("font_size", 26)
	if change.is_valid():
		f.text_changed.connect(change)
	return f


func _show_rooms() -> void:
	if _list == null or not is_instance_valid(_list):
		return
	Kit.clear(_list)
	if _rooms.is_empty():
		_list.add_child(Kit.small(Kit.para(Loc.t("birga.qidiryapman"), "IzohQora"), 21))
	for key: String in _rooms:
		var r: Dictionary = _rooms[key].room
		var full: bool = r.count >= r.most
		var b := Kit.button("%s   %d/%d" % [Loc.t("birga." + r.mode) if r.mode in ["himoya", "talon", "poyga"] else "", r.count, r.most], "TugmaYashil",
				func() -> void: _enter(Party.now.join.bind(r.address, r.port)), "", 66)
		b.disabled = full
		_list.add_child(Kit.column([Kit.fit(Kit.label(r.name, "NomQora"), 400.0), Kit.small(b, 23)], 2))


func _process(delta: float) -> void:
	if _finder and _list != null:
		_finder.poll(delta)
		for key: String in _rooms.keys():
			if Time.get_ticks_msec() - int(_rooms[key].seen) > 6500:
				_rooms.erase(key)
				_show_rooms()


func _host(mode: String, how: String) -> void:
	_said = ""
	if not Party.now.host(mode, how):
		_said = Loc.t("birga.ochilmadi")
		refresh()


func _enter(join: Callable) -> void:
	_said = ""
	_joining = join.call()
	if not _joining:
		_said = Loc.t("birga.javob_yoq")
	refresh()


func _wait() -> void:
	frame(Loc.t("birga.nom"), Kit.column([Kit.space(), Kit.label(Loc.t("birga.kiryapman"), "Sarlavha", HORIZONTAL_ALIGNMENT_CENTER), Kit.space()], 0))


# --- in the room ------------------------------------------------------------------------

func _room() -> void:
	_joining = false
	if _finder:
		_finder.close()
		_finder = null
		_rooms.clear()
	var p := Party.now
	var room := p.room
	var versus: bool = room.mode == "talon"
	var sides := []
	for side in 2 if versus else 1:
		var list := Kit.column([Kit.fit(Kit.label(Loc.t(["birga.karvonchilar", "birga.qaroqchilar"][side]) if versus else Loc.t("birga.kimlar"), "NomQora"), 230.0 if versus else 420.0)], 8)
		for q: Dictionary in room.players:
			if versus and int(q.side) != side:
				continue
			var mark := Kit.icon("tayyor_qora" if q.ready else "kun_qora", 34)
			mark.modulate.a = 1.0 if q.ready else 0.35
			list.add_child(Kit.row([mark, Kit.wide(Kit.fit(Kit.label(q.name + (" (%s)" % Loc.t("birga.sen") if int(q.id) == p.me else ""), "NomQora"), 190.0 if versus else 380.0))], 10))
		sides.append(Kit.wide(Kit.panel("PanelOq", Kit.scroll(Kit.margins(list, 4, 0, 10, 0)))))
	var right := Kit.column([], 12)
	if not _last.is_empty():
		right.add_child(_result())
		right.add_child(HSeparator.new())
	if p.code != "":
		right.add_child(Kit.label(Loc.t("birga.kod_shu", {"kod": p.code}), "SarlavhaQora"))
	elif p.finder:
		right.add_child(Kit.small(Kit.para(Loc.t("birga.wifi_izoh", {"manzil": ", ".join(Finder.addresses())}), "IzohQora"), 20))
	right.add_child(Kit.small(Kit.para(Loc.t("birga.%s_izoh" % room.mode), "MatnQora"), 22))
	if p.hosting():
		right.add_child(Kit.small(Kit.button(Loc.t("birga.joy", {"nom": _place()}), "TugmaKul", p.next_place, "xarita_qora", 62), 23))
	else:
		right.add_child(Kit.label(Loc.t("birga.joy", {"nom": _place()}), "NomQora"))
	if versus:
		right.add_child(Kit.small(Kit.button(Loc.t("birga.taraf"), "TugmaNil", p.change_side, "", 62), 23))
		right.add_child(Kit.small(Kit.para(Loc.t("birga.bosh_joy"), "IzohQora"), 19))
	right = Kit.column([Kit.tall(Kit.scroll(Kit.margins(right, 0, 0, 10, 0)))], 10)
	var mine := p.player(p.me)
	if p.hosting():
		var go := Kit.button(Loc.t("birga.boshla"), "TugmaSariq", p.start, "", 84)
		go.disabled = not p.may_start()
		right.add_child(go)
		if go.disabled:
			right.add_child(Kit.small(Kit.label(Loc.t("birga.kutamiz"), "IzohQora", HORIZONTAL_ALIGNMENT_CENTER), 20))
	else:
		right.add_child(Kit.button(Loc.t("birga.tayyorman" if not mine.get("ready", false) else "birga.tayyor_emas"), "TugmaSariq" if not mine.get("ready", false) else "TugmaKul",
				func() -> void: p.ready_(not mine.get("ready", false)), "", 84))
	var paper := Kit.panel("PanelOq", Kit.margins(right, 6, 0, 6, 0))
	paper.custom_minimum_size.x = 440
	frame(Loc.t("birga." + room.mode), Kit.row(sides + [paper], 14))


func _place() -> String:
	return Loc.t("birga.joy_%d" % (int(Party.now.room.place) + 1))


func _result() -> Control:
	var list := Kit.column([Kit.label(Loc.t("birga.natija"), "NomQora")], 4)
	match str(_last.get("mode", "")):
		"himoya":
			list.add_child(Kit.label(Loc.t("birga.natija_himoya", {"n": int(_last.wave), "k": int(_last.beaten)}), "MatnQora"))
		"talon":
			var a: float = int(_last.a) * 1000.0 + float(_last.left[0])
			var b: float = int(_last.b) * 1000.0 + float(_last.left[1])
			var mine: bool = Party.now.me in _last.a_ids
			var word := "birga.durang" if absf(a - b) < 0.5 else ("birga.yutding" if (a > b) == mine else "birga.yutqazding")
			list.add_child(Kit.label(Loc.t(word), "SarlavhaQora"))
			list.add_child(Kit.label(Loc.t("birga.natija_talon", {"a": int(_last.a if mine else _last.b), "b": int(_last.b if mine else _last.a)}), "MatnQora"))
		"poyga":
			for r: Dictionary in _last.list:
				list.add_child(Kit.row([Kit.label("%d." % int(r.rank), "NomQora"), Kit.wide(Kit.fit(Kit.label(r.name, "NomQora"), 230.0)),
						Kit.label("%.1f" % float(r.time) if float(r.time) >= 0.0 else "-", "MatnQora")], 8))
	return list
