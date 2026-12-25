extends SceneTree
## Battles led by a hand that can, one that only strikes and one that stands
## and looks. The better hand must do better, nobody may be stuck, the caravan
## stands afterwards where it stood, and the load that is gone is really gone.
##   godot --headless --path game -s tests/jang.gd

const Hand := preload("res://tests/hand.gd")
const ROUNDS := 6

var bad := 0
var game: Game


func _initialize() -> void:
	root.size = Vector2i(1280, 720)
	Save.erase()
	seed(11)
	game = load("res://scenes/main.tscn").instantiate()
	root.add_child(game)
	await process_frame
	game.new_game(5)
	game._drop_windows()
	game._forget_jobs()
	game.k.city = "samarqand"
	game.ride_out("shoh_yoli")
	var line := Land.path(game.k.world.map, "shoh_yoli", "samarqand")
	game.world.put(Land.point(line, 480.0), 2.9)
	await _modes()
	await _odds()
	await _whole()
	Save.erase()
	print("NATIJA: jang joyida" if bad == 0 else "XATO: %d ta" % bad)
	game.free()
	await create_timer(0.4).timeout
	quit(mini(bad, 1))


func _check(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		print("XATO: ", what)


## [guards, bandits, title, level of arms]: from the first trip to the last.
func _odds() -> void:
	var k := game.k
	for now: Array in [[2, 4, 0, 0], [4, 6, 0, 0], [4, 8, 1, 1], [8, 12, 2, 1], [14, 18, 3, 2], [20, 26, 4, 3]]:
		k.guards = now[0]
		k.title = now[1 + 1]
		k.camels = 4 + now[2] * 2
		k.arms = {"qilich": now[3], "kamon": now[3], "sovut": now[3]}
		k.gang = {"size": now[1], "boss": "", "brace": false, "fled": false}
		print("eski hisob: %.2f" % Bandits.win_chance(k))
		var won := []
		for skill in 3:
			var wins := 0
			var time := 0.0
			var lost := 0.0
			var fallen := 0
			var beaten := 0
			for i in ROUNDS:
				var b := Battle.new(game, now[1], "")
				game.world.add_child(b)
				var t := Hand.through(b, skill)
				_check(b.ended, "jang tugamadi: %s, qo'l %d" % [now, skill])
				time += t
				wins += int(b._won)
				lost += b.lost()
				fallen += b.fallen
				beaten += b.beaten
				b.free()
			won.append(wins)
			print("%-15s qo'l %d: %2d/%d yutdi, %3.0f s, yuk -%2.0f%%, yiqilgan qo'riqchi %.1f, qaroqchi %.1f" % [now, skill, wins, ROUNDS, time / ROUNDS, lost / ROUNDS * 100.0, fallen / float(ROUNDS), beaten / float(ROUNDS)])
			await process_frame
		_check(won[2] >= won[0], "%s: yaxshi qo'l yomonroq" % [now])
		_check(won[2] >= ROUNDS * 3 / 4, "%s: yaxshi qo'l ham yuta olmayapti" % [now])
		_check(won[0] <= ROUNDS / 2, "%s: qarab turgan ham yutadi" % [now])


## The other kinds of battle: a strange caravan that is attacked, and the gate of
## one's own fort. [mode, guards, foes, title, arms, archers on the wall]
func _modes() -> void:
	var k := game.k
	var place := game.world.rider.place
	for now: Array in [["karvon", 6, 6, 1, 1, 0], ["karvon", 14, 12, 3, 2, 0], ["qala", 6, 9, 2, 1, 1], ["qala", 14, 18, 3, 2, 3]]:
		k.guards = now[1]
		k.title = now[3]
		k.arms = {"qilich": now[4], "kamon": now[4], "sovut": now[4]}
		var won := []
		for skill in 3:
			var wins := 0
			var time := 0.0
			var lost := 0.0
			var kinds := {}
			for i in ROUNDS:
				var b := Battle.new(game, now[2], "", place + Vector2(22, 0), null, now[0])
				b.towers = now[5]
				b.order = Array(BattleScreen.ORDERS)[i % 3]
				game.world.add_child(b)
				var t := Hand.through(b, skill)
				_check(b.ended, "%s: jang tugamadi" % [now])
				time += t
				wins += int(b._won)
				lost += b.lost()
				for f in b.theirs:
					kinds[f.kind] = true
				b.free()
			won.append(wins)
			print("%-28s qo'l %d: %d/%d yutdi, %3.0f s, yo'qotish %2.0f%% %s" % [now, skill, wins, ROUNDS, time / ROUNDS, lost / ROUNDS * 100.0, kinds.keys() if skill == 2 else ""])
			await process_frame
		_check(won[2] >= ROUNDS * 3 / 4, "%s: yaxshi qo'l ham yuta olmayapti" % [now])
		_check(won[0] <= ROUNDS * 2 / 3 or now[0] == "qala", "%s: qarab turgan ham yutadi" % [now]) # behind a wall the guards may do it alone


## From the question on the road to the words after the battle.
func _whole() -> void:
	var k := game.k
	for skill in 3:
		k.guards = 1 if skill == 0 else 6
		k.title = 1
		k.camels = 8
		k.arms = {}
		k.cargo.tuz = 40
		k.grudge = 0
		k.state = Karvon.State.ROAD
		var place := game.world.rider.place
		var hour := game.world.clock.time
		var nodes := game.world.get_children()
		k.trip.pos = place
		k.trip.zone = "shoh"
		Bandits.meet(k, 7)
		k.state = Karvon.State.BANDITS
		var money := k.money
		var done := [false]
		game.busy = true
		var go := func() -> void:
			await Encounter.new(game).bandits()
			done[0] = true
		go.call()
		for i in 6000:
			if done[0]:
				break
			await process_frame
			if game.windows.is_empty():
				continue
			var top: Screen = game.windows[-1]
			if top is TalkScreen:
				if top.choices.is_empty() or top.at < top.lines.size() - 1:
					top._next()
				else:
					top._choose(range(top.choices.size()).filter(func(j: int) -> bool: return top.choices[j].text == Loc.t("qaroqchi.jang"))[0])
			elif top is BattleScreen:
				var battle: Battle = top.battle
				for j in 10:
					if not battle.ended:
						Hand.lead(battle, skill, 0.05)
						battle.tick(0.05)
		game.busy = false
		_check(done[0], "suhbatdan jangacha: tugamadi, qo'l %d" % skill)
		_check(k.state == Karvon.State.ROAD, "jangdan keyin karvon yo'lda emas")
		_check(game.world.rider.place.distance_to(place) < 0.1 and is_equal_approx(game.world.clock.time, hour), "karvon joyidan qo'zg'aldi yoki soat o'zgardi")
		await process_frame
		var left := game.world.get_children().filter(func(n: Node) -> bool: return not n in nodes)
		_check(left.is_empty(), "jangdan nimadir qoldi: %s" % [left])
		_check(game.world.caravan.visible and game.world.rider.visible and not game.world.timeless and not game.held, "dunyo qaytmadi")
		if skill == 2:
			_check(k.cargo.tuz == 40 and k.money > money and k.grudge == 0, "g'olibga o'lja yo'q: %d, %d" % [k.cargo.tuz, k.money - money])
		if skill == 0:
			_check(k.cargo.tuz < 40 and k.grudge == 1, "mag'lub hech narsa yo'qotmadi: tuz %d, alam %d" % [k.cargo.tuz, k.grudge])
