extends SceneTree
## The pictures of the store page (dokon/rasm_1..8), staged and taken by the game itself. Clears the save!
##   godot --path game --resolution 1920x1080 -s tools/dokon.gd -- /folder
var g
const Hand := preload("res://tests/hand.gd")
func shot(n):
	for i in 4: await process_frame
	root.get_texture().get_image().save_png("%s/rasm_%d.png" % [OS.get_cmdline_user_args()[0], n])
func _initialize():
	root.size = Vector2i(1920, 1080); seed(4)
	Save.erase(); Options.load_file(); Options.quality = 1; Options.fps = false; Options.language = "uz"; Options.save_file()
	g = load("res://scenes/main.tscn").instantiate(); root.add_child(g)
	while g.windows.is_empty(): await process_frame
	g.new_game(7); g._drop_windows(); g._forget_jobs()
	var k = g.k
	k.flags.region = 3; k.title = 2; k.money = 18400; k.flags.qala_hujjat = true; k.flags.xolmat = true; k.flags.bahrom = true; k.flags.zumrad = true
	k.camels = 9; k.guards = 9; k.arms = {"qilich":2,"kamon":1,"sovut":1}
	k.cargo.tuz = 0; k.cargo.ipak = 24; k.paid.ipak = 3000; k.cargo.gilam = 12; k.paid.gilam = 2600; k.cargo.qogoz = 30; k.paid.qogoz = 1400
	k.day = 41
	for id in k.world.map.places: k.places[id] = true
	k.city = "buxoro"
	var w = g.world
	# 1: road
	g.ride_out("shoh_yoli")
	w.put(Land.point(Land.path(k.world.map, "shoh_yoli", "buxoro"), 760.0), 0.9)
	g.trip.move(w.rider.place); g._forget_jobs(); g._drop_windows()
	w.clock.time = 67
	var line = w.traffic.line
	for i in 120:
		w.rider.steer = (Land.point(line, Land.nearest(line, w.rider.place).along + 25.0) - w.rider.place).normalized() * 0.6
		w._process(0.05)
	g.hud.visible = true
	g.held = false
	await shot(1)
	# 3: battle
	g._forget_jobs(); g._drop_windows(); g.busy = true
	w.clock.time = 60
	var go = func(): await Fight.battle(g, 13, "qora_bori")
	go.call()
	while g.windows.is_empty() or not g.windows[-1] is BattleScreen: await process_frame
	var s = g.windows[-1]
	s.set_process(false)
	var t = 0.0
	while t < 6.4 and not s.battle.ended:
		Hand.lead(s.battle, 1 if t > 2.6 else 0, 0.04); s._process(0.04); t += 0.04
	await shot(3)
	while not s.battle.ended:
		Hand.lead(s.battle, 2, 0.05); s.battle.tick(0.05)
	for i in 10: await process_frame
	g._forget_jobs(); g._drop_windows()
	# 4: fort
	Fort.found(k, "qala_bog"); k.money = 200000
	while k.fort.step < 5: Fort.grow(k)
	k.money = 18400; k.fort.people = 44
	k.fort.built = {"dehqon": 3, "kulol": 2, "soqchi": 3, "toquvchi": 2, "rastachi": 2, "bogbon": 1, "temirchi": 1, "tabib": 1}
	k.fort.hands = {"dehqon": 9, "kulol": 6, "soqchi": 9, "toquvchi": 7, "rastachi": 6, "bogbon": 3, "temirchi": 3, "tabib": 1}
	k.fort.purse = 2480.0; k.fort.food = 160.0; k.fort.store = {"gilam": 34.0, "sopol": 52.0, "polat": 11.0}; k.fort.raid = k.day + 20
	w.clock.time = 66
	QalaScreen.page = 0
	w.forts.know(k)
	g.open(QalaScreen.new(g))
	await shot(4)
	g._drop_windows(); w.unlook()
	# towns
	k.state = Karvon.State.TOWN; k.trip = {}
	for c in ["samarqand"]:
		k.city = c
		g.come_to_town()
		w.clock.time = 34
		var a = ArrivalScreen.new(g, c, false)
		g.held = true
		g.open(a)
		await process_frame
		a.set_process(false)
		for f in 3:
			for i in 26: a._process(0.05)
			if not is_instance_valid(a): break
			await process_frame
			root.get_texture().get_image().save_png("%s/rasm_5_%d.png" % [OS.get_cmdline_user_args()[0], f])
		g.close(a); g.held = false; w.unlook()
	k.city = "samarqand"; g.come_to_town()
	# 2: market
	g.town()
	g.open(MarketScreen.new(g))
	await shot(2)
	g._drop_windows()
	g.town()
	var m = MapScreen.new(g)
	g.open(m)
	await shot(6)
	g._drop_windows()
	# Suho
	Band.start(g)
	for i in 400:
		await process_frame
		if g.windows.is_empty(): continue
		var top = g.windows[-1]
		if top is DenScreen: break
		if top is TalkScreen:
			top._shown = 1e6
			if top.choices.is_empty() or top.at < top.lines.size() - 1: top._next()
			else: top._choose(0)
	k = g.k
	k.outlaw.den = 3; k.guards = 17; k.outlaw.fear = 44.0; k.outlaw.hunt = 37.0; k.money = 1260; k.camels = 6
	DenScreen.page = 0
	g.windows[-1].refresh()
	await shot(7)
	g._forget_jobs(); g.held = false
	g._drop_windows(); g.k = null
	g.open(PartyScreen.new(g))
	var p = Party.now
	p.name_ = "Sardor"
	p.host("poyga", "yolg'iz")
	for q in [["Akmal", true], ["Dilnoza", true], ["Jasur", true]]:
		p.room.players.append({"id": p.room.players.size() + 1, "name": q[0], "side": 0, "ready": q[1]})
	p.start()
	await process_frame
	var r = p.game_
	r.set_process(false)
	var paces = {2: 9.6, 3: 9.9, 4: 9.3}
	for i in 420:
		g._process(0.03)
		var to = r.spec.gates[mini(r.runners[r.my].gate + 1, r.last())]
		g.world.rider.steer = (to - g.world.rider.place).normalized() * (0.84 if r.clock < 6.0 else 1.0) if r.clock > 0 else Vector2.ZERO
		for id in r.runners:
			if id > 1:
				r.runners[id].bot = true; r.runners[id].pace = paces[id]
		g.world._process(0.03); r.step(0.03)
	await shot(8)
	quit()
