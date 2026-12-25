extends SceneTree
## Checks the rules one by one, without a player:
##   godot --headless --path game -s tests/rules.gd

var world := Karvon.load_world()
var failed := false


func _init() -> void:
	for check: String in ["_map", "_texts", "_events", "_free_money", "_give_back", "_handshake", "_promise",
			"_standing", "_credit", "_toll", "_water", "_chances", "_risk", "_calm", "_wander", "_same_seed", "_save", "_unlucky", "_beasts", "_guide", "_history", "_routes", "_blades", "_ledger", "_estate", "_board", "_second", "_scout", "_raid"]:
		call(check)
	print("NATIJA: ", "XATO BOR" if failed else "hammasi joyida")
	quit(1 if failed else 0)


## To rob pays once or twice, not for a living: the fines eat it up.
func _raid() -> void:
	for title in 5:
		var gain := 0.0
		var fines := 0.0
		for g in 60:
			var k := Karvon.new(world, g + 1)
			k.flags.region = 3
			k.title = title
			k.camels = 30
			Road.wander(k)
			for i in 6:
				var party := Raid.look(k, ["karvon", "karvon", "arava"][i % 3])
				var before := k.load_weight()
				var got := Raid.won(k, party)
				_expect(k.load_weight() <= k.capacity() and k.load_weight() >= before, "o'lja sig'magan joyga tiqildi")
				for good: String in got:
					gain += got[good] * float(world.goods[good].price) * 0.85
				if Raid.gate_shut(k):
					fines += Raid.fine(k)
					Raid.pay_fine(k)
					_expect(not Raid.gate_shut(k), "tovon to'landi, darvoza hali yopiq")
		print("talon, martaba %d: bitta hujumdan %4.0f tanga, shundan tovonga %4.0f" % [title, gain / 360.0, fines / 360.0])
		_expect(fines > gain * 0.25, "talon bexatar daromad bo'lib qoldi")
	var k := Karvon.new(world, 3)
	k.infamy = 40.0
	_expect(is_equal_approx(Raid.toll_times(k), 2.0) and not Raid.gate_shut(k), "badnomlik 40 da boj")
	k.orders.clear()
	for i in 10:
		Market.pass_day(k)
	_expect(k.orders.is_empty(), "badnomga buyurtma berildi")
	for i in 50:
		k.pass_day()
	_expect(k.infamy == 0.0, "badnomlik unutilmadi")


## A scout knows the evening beforehand, but does not change its odds.
func _scout() -> void:
	var met := [0, 0]
	var spot: Vector2 = Land.point(world.map.roads.qum_yoli.line, 900.0)
	for g in 1200:
		for way in 2:
			var k := Karvon.new(world, g + 1)
			k.calm_until = 0
			k.money = 5000
			k.guards = 2
			Road.wander(k)
			_expect(not Scout.may(k), "otsiz razvedka")
			k.beasts.ot = 1
			var lurk := -1
			if way == 1:
				_expect(Scout.may(k), "ot bor, razvedka yo'q")
				lurk = Scout.look(k, spot)
				_expect(not Scout.may(k), "bir kunda ikki razvedka")
			Road.day_at(k, spot, [])
			var came := k.state == Karvon.State.WARNING
			met[way] += int(came)
			_expect(way == 0 or came == (lurk > 0), "razvedka aytgani chiqmadi")
			if way == 1 and not came:
				k.state = Karvon.State.ROAD
				_expect(Scout.may(k), "ertasiga ham razvedka yo'q")
	print("razvedka: razvedkasiz %d, razvedka bilan %d / 1200 uchrashuv" % met)
	_expect(absi(met[0] - met[1]) < 90, "razvedka ehtimolni o'zgartirdi: %s" % [met])
	var k := Karvon.new(world, 3)
	k.beasts.ot = 1
	k.guards = 3
	Road.wander(k)
	k.trip.lurk = 10
	Scout.meet(k, true)
	_expect(k.state == Karvon.State.BANDITS and k.gang.brace and k.gang.size == 7, "ustiga bosish: %s" % k.gang)


## Workshops, inns, the store and titles: nothing appears from nowhere.
func _estate() -> void:
	var k := Karvon.new(world, 4)
	k.money = 100000
	_expect(not Estate.build_shop(k), "karvonchi ustaxona ochdi")
	_expect(Estate.rise(k) and k.title == 1, "boy karvonchi karvonboshi bo'lmadi")
	_expect(not Estate.rise(k), "ustaxonasiz savdogar bo'ldi")
	var before := Ledger.worth(k)
	_expect(Estate.build_shop(k) and Ledger.worth(k) == before, "ustaxonaga ketgan pul boylikdan yo'qoldi")
	_expect(not Estate.build_inn(k), "savdogar bo'lmay saroy qurdi")
	for i in 60:
		k.pass_day()
	var full := Estate.shop_room(k, "samarqand")
	_expect(int(k.shops.samarqand.stock) == full, "ombor to'lib to'xtamadi: %s / %d" % [k.shops.samarqand.stock, full])
	var money := k.money
	var n := Estate.fetch(k, 9999)
	_expect(n > 0 and k.load_weight() <= k.capacity() and money - k.money == n * 14 and k.paid.qogoz == n * 14, "tayyor mol noto'g'ri olindi: %d" % n)
	_expect(Estate.rise(k) and k.title == 2, "savdogar bo'lmadi")
	k.city = "xiva"
	_expect(Estate.build_shop(k) and Estate.build_inn(k), "Xivada qurib bo'lmadi")
	k.cargo.tuz = 5
	k.paid.tuz = 100
	k.cargo.qogoz = 0
	k.paid.qogoz = 0
	_expect(Estate.supply(k, 99) == 5 and k.cargo.tuz == 0 and k.paid.tuz == 0, "tuz ustaxonaga berilmadi")
	for i in 30:
		k.pass_day()
	_expect(absf(k.shops.xiva.stock - 5.0) < 0.01, "tuz tugagach ham ishladi: %s" % k.shops.xiva.stock)
	_expect(k.inns.xiva.purse == 15 * 15 and Estate.take_purse(k) == 225 and Estate.take_purse(k) == 0, "mehmon puli noto'g'ri")
	Market.buy(k, "moyna", 4)
	var worth := Ledger.worth(k)
	_expect(Estate.put_in(k, "moyna", 99) == 4 and k.cargo.moyna == 0 and Ledger.worth(k) == worth, "ombor boylikni o'zgartirdi")
	_expect(Market.give_back(k, "moyna", 4) == 0, "ombordagi mol bozorga qaytarildi")
	_expect(Estate.take_out(k, "moyna", 3) == 3 and Estate.stored(k, "xiva", "moyna") == 1 and Market.sellable(k, "moyna") == 3, "ombordan olib sotib bo'lmaydi")
	var chance := 0.0
	k.guards = 4
	k.gang = {"size": 5, "brace": false, "fled": false}
	chance = Bandits.win_chance(k)
	_expect(Estate.arm(k, "qilich") and Bandits.win_chance(k) > chance, "qilich jangda yordam bermadi")
	var again := Karvon.from_save(world, k.to_save())
	_expect(again.shops == k.shops and again.inns == k.inns and again.arms == k.arms and again.title == k.title, "mulk saqlanmadi")


func _map() -> void:
	var m: Dictionary = world.map
	for road: Array in [["shoh_yoli", 5], ["qum_yoli", 3], ["daryo_yoli", 7], ["qizilqum", 4], ["kesh_yoli", 2], ["nasaf_yoli", 4]]:
		var days := ceili((m.roads[road[0]].length - Road.SLACK) / m.speed)
		_expect(days == road[1], "%s %d kun bo'lib qoldi" % [road[0], days])
	for id: String in m.places:
		var p: Vector2 = m.places[id].pos
		_expect(p.x >= m.edge[0] and p.y >= m.edge[1] and p.x <= m.edge[2] and p.y <= m.edge[3], "chegaradan tashqarida: " + id)
	for want: Array in [["samarqand", "shahar"], ["qarnob_qudugi", "qarnob"], ["karmana", "shoh"], ["eski_sardoba", "qizilqum"],
			["hazorasp", "daryo"], ["tuproqqala", "qalalar"], ["oq_tepa", "qizilqum"], ["benetnash_jari", "qarnob"]]:
		var z: String = Land.zone(m, m.places[want[0]].pos).id
		_expect(z == want[1], "%s %s hududida chiqdi" % [want[0], z])
	var hidden: Array = Land.stops(m, m.roads.shoh_yoli.line).map(func(s: Dictionary) -> String: return s.place)
	_expect(not "tashlandiq_bog" in hidden, "sirli joy yo'l ustida turibdi")
	var v: Vector2 = m.places.qirq_tuya.pos
	_expect(absf(v.y - m.places.eski_sardoba.pos.y - 600.0) < 60.0, "A izi: sardobadan bir kun shimolda emas")
	_expect(v.distance_to(m.places.kechuv.pos) < 620.0, "B izi: kechuvdan bir kunlik joyda emas")


## A line on a phone: at most 100 letters, and every name in the data exists.
func _texts() -> void:
	var zones: Array = world.map.zones.map(func(z: Dictionary) -> String: return z.id)
	for id: String in world.event_list:
		var e: Dictionary = world.event_list[id]
		_short(id, e.text)
		for z: String in e.get("where", []):
			_expect(z in zones, "%s: %s degan hudud yo'q" % [id, z])
		for c: Dictionary in e.get("choices", [e]):
			_short(id, c.text)
			for o: Dictionary in c.out:
				_short(id, o.text)
	for id: String in world.story.quests:
		var q: Dictionary = world.story.quests[id]
		_short(id, q.journal)
		_expect((world.map.places.has(q.place) or q.place in ["qala", "uya", "yol"]) or q.place in zones, "%s: %s degan joy yo'q" % [id, q.place])
		for other: String in q.get("need", {}).get("done", []):
			_expect(world.story.quests.has(other), "%s: %s degan topshiriq yo'q" % [id, other])
		for e: String in q.ends:
			_short(id, q.ends[e].text)
	for id: String in world.news_list:
		var n: Dictionary = world.news_list[id]
		_short(id, n.text)
		for where: String in n.get("cities", []):
			_expect(world.cities.has(where), "%s: %s degan shahar yo'q" % [id, where])
		for where: String in n.get("zones", []):
			_expect(where in zones, "%s: %s degan hudud yo'q" % [id, where])
		for where: String in n.get("roads", []):
			_expect(world.map.roads.has(where), "%s: %s degan yo'l yo'q" % [id, where])


func _short(id: String, text: String) -> void:
	_expect(text.length() <= 100, "%s: matn uzun (%d): %s" % [id, text.length(), text])


## Every choice of every event, in good and bad luck, leaves a sound caravan.
func _events() -> void:
	for id: String in world.event_list:
		for i in 3:
			for luck in 12:
				var k := _on_road(luck)
				k.guards = 4
				k.flags.bahrom = true
				Events.begin(k, id)
				var list := Events.choices(k)
				if i >= list.size() or not list[i].open:
					continue
				_expect(Events.choose(k, i) != "", id + ": javob matni yo'q")
				if k.event.has("offer"):
					Events.take_offer(k, 3)
				_expect(k.event.is_empty() and k.state in [Karvon.State.ROAD, Karvon.State.WARNING], "%s %d: o'yin to'xtab qoldi" % [id, i])
				_expect(k.money >= 0 and k.guards >= 0 and k.camels >= 2 and k.water >= 0.0 and k.water <= k.water_room(), "%s %d: noto'g'ri son" % [id, i])
				for good: String in k.cargo:
					_expect(k.cargo[good] >= 0 and k.paid[good] >= 0, "%s %d: yuk manfiy" % [id, i])


## Buying and selling in one town on one day must never earn anything: not
## with an order open, not in a week of high prices, not after a handshake.
func _free_money() -> void:
	for city: String in world.cities:
		for good: String in world.goods:
			for order: int in [0, 20]:
				for news: String in ["", "toy", "gilam_kop"]:
					for hand: String in ["", "ol", "sot"]:
						var k := Karvon.new(world, 7)
						k.city = city
						k.orders = {city: {"good": good, "units": order, "until": 99, "promised": true}}
						k.news = [] if news == "" else [{"id": news, "city": city, "until": 99, "known": true}]
						k.haggle = {} if hand == "" else {"side": hand, "good": good, "won": 7, "tries": 0}
						Market.buy(k, good, 20)
						Market.sell(k, good, 99)
						Market.give_back(k, good, 99)
						_expect(k.money <= 1000, "%s, %s %s %s: tekin pul" % [city, good, news, hand])


func _give_back() -> void:
	var k := Karvon.new(world, 3)
	var before: float = k.shift.samarqand.ipak
	Market.buy(k, "ipak", 4)
	Market.give_back(k, "ipak", 1)
	Market.give_back(k, "ipak", 9)
	_expect(k.money == 1000 and k.cargo.ipak == 0 and k.paid.ipak == 0, "qaytarilgan mol puli to'liq qaytmadi")
	_expect(is_equal_approx(k.shift.samarqand.ipak, before), "qaytarilgandan keyin narx o'zgarib qoldi")


func _handshake() -> void:
	var sums := {2: 0, 4: 0, 6: 0}
	for g in 300:
		for a: int in sums:
			var k := Karvon.new(world, g)
			Deals.shake(k, "ol", "ipak")
			_expect(Deals.shake(k, "ol", "ipak") == -1, "bir kunda ikki marta qo'l tashlandi")
			while Deals.ask(k, a) == "yoq":
				pass
			sums[a] += roundi(Deals.gain(k, "ol", "ipak") * 100)
			_expect(Deals.gain(k, "ol", "tuz") == 0.0 and Deals.gain(k, "sot", "ipak") == 0.0, "chegirma boshqa molga o'tib ketdi")
	_expect(sums[2] > 300 and sums[6] < sums[4] * 2, "bitta javob doim eng yaxshi bo'lib qoldi: %s" % sums)


func _promise() -> void:
	var k := Karvon.new(world, 1)
	k.orders = {"samarqand": {"good": "gilam", "units": 2, "until": 5, "promised": false}, "buxoro": {"good": "ipak", "units": 2, "until": 5, "promised": false}}
	_expect(not Deals.promise(k, "samarqand"), "xaridor eshigida va'da berib bo'lmaydi")
	_expect(Deals.promise(k, "buxoro") and not Deals.promise(k, "buxoro"), "va'da bir marta beriladi")
	Market.buy(k, "ipak", 2)
	k.today = {}
	k.city = "buxoro"
	Market.sell(k, "ipak", 2)
	_expect(k.rep.savdogar == 0.5, "bajarilgan va'da obro' bermadi")
	k.orders = {"xiva": {"good": "ipak", "units": 2, "until": k.day, "promised": true}}
	k.pass_day()
	_expect(k.rep.savdogar == -0.5, "buzilgan va'da obro'ni tushirmadi")


## Every step of standing in docs/QOIDALAR.md changes something.
func _standing() -> void:
	var zone := {}
	for z: Dictionary in world.map.zones:
		zone[z.id] = z
	for group in Karvon.GROUPS:
		var before := ""
		for step in [-2, 0, 1, 2, 3]:
			var k := Karvon.new(world, 4)
			k.news = []
			k.cargo.gilam = 10
			k.city = "buxoro"
			k.orders = {"buxoro": {"good": "ipak", "units": 5, "until": 99, "promised": false}}
			k.add_rep(group, step)
			Deals.pay_toll(k)
			k.money = 5000
			k.city = "samarqand"
			var facts := [Deals.credit_limit(k), Market.buy_price(k, "tuz"), Deals.toll_rate(k), k.tamga.until, k.water_room(),
					k.places.has("qarnob_qudugi"), Road._well(k, "oq_tepa"), snappedf(Road.danger(k, zone.shoh), 0.1), snappedf(Road.danger(k, zone.qarnob), 0.1)]
			Bandits.meet(k, 4)
			facts.append(k.gang.size)
			facts.append(k.rank("qaroqchi") >= 1)
			facts.append(k.rank("qaroqchi") >= 2)
			k.city = "buxoro"
			facts.append(Market.sell_price(k, "ipak"))
			_expect(str(facts) != before, "%s %+d: obro' hech narsani o'zgartirmadi" % [group, step])
			before = str(facts)


## Goods on credit are no gift: whoever does not pay loses the money anyway.
func _credit() -> void:
	var k := Karvon.new(world, 1)
	_expect(Deals.buy_on_credit(k, "ipak", 9) == 0, "notanish odamga nasiya berildi")
	k.rep.savdogar = 2.0
	var n := Deals.buy_on_credit(k, "ipak", 9)
	_expect(n > 0 and k.money == 1000 and k.credit.sum <= 800, "nasiya noto'g'ri")
	_expect(Market.give_back(k, "ipak", 9) == 0 and Market.sell(k, "ipak", 9) == 0, "nasiyaga olingan mol naqd pulga aylandi")
	_expect(Deals.credit_limit(k) == 0, "ikkinchi nasiya berildi")
	var sum: int = k.credit.sum
	for i in 14:
		k.pass_day()
	Market.arrive(k)
	_expect(k.money == 1000 - sum and k.credit.is_empty() and k.rep.savdogar == 1.0, "muddati o'tgan nasiya undirilmadi")
	_expect(not Deals.pay_credit(k), "yo'q qarz to'landi")


## The book is honest: buying animals or paying the inn is no loss, trade shows
## as it was, and a saved book is the same book.
func _ledger() -> void:
	var k := Karvon.new(world, 5, true)
	var start := Ledger.worth(k)
	k.buy_camel()
	Market.buy(k, "qogoz", 10)
	_expect(Ledger.worth(k) == start, "xarid boylikni o'zgartirdi: %d, %d" % [start, Ledger.worth(k)])
	k.money += 9000
	start = Ledger.worth(k)
	k.quests["1.7"] = {"done": false, "have": 0, "until": 0}
	Story.finish(k, "1.7", "tolandi")
	_expect(k.flags.qarz == 0 and Ledger.worth(k) == start + 2 * int(world.camel.price), "qarz uzilishi yo'qotish bo'lib yozildi: %d, %d" % [start, Ledger.worth(k)])
	start = Ledger.worth(k)
	for q: String in ["S1", "S2", "2.9"]:
		k.money += 6000
		var before := Ledger.worth(k)
		k.quests[q] = {"done": false, "have": 0, "until": 0}
		Story.finish(k, q, "tolandi")
		_expect(Ledger.worth(k) == before, "%s: saroyga to'langani daftarda yo'q" % q)
	Road.depart(k, "shoh_yoli")
	k.state = Karvon.State.TOWN
	k.city = "buxoro"
	k.day += 5
	k.money += 300
	Road.depart(k, "shoh_yoli")
	var trips := Ledger.trips(k)
	_expect(trips.size() == 1 and trips[0].gain == 300 and trips[0].days == 5 and trips[0].from == "samarqand" and trips[0].to == "buxoro", "daftar noto'g'ri: %s" % [trips])
	_expect(Karvon.from_save(world, k.to_save()).ledger == k.ledger, "daftar saqlanmadi")
	for i in 200:
		Ledger.note(k)
	_expect(k.ledger.size() == Ledger.KEEP, "daftar cheksiz o'syapti")


## Reading the enemy: watching pays, guessing gains nothing, standing still
## changes nothing, and what was gained does not go on into the next fight.
## What a battle has cost is what was seen in it, neither more nor less.
func _blades() -> void:
	var k := Karvon.new(world, 5)
	k.guards = 3
	k.camels = 8
	k.cargo.tuz = 100
	k.grudge = 2
	Bandits.meet(k, 5)
	var plain := Bandits.win_chance(k)
	Bandits.brace(k)
	_expect(Bandits.win_chance(k) > plain and Bandits.spirit(k) > 0.0, "saf tortish yordam bermadi")
	k.guards = 10
	var money := k.money
	Bandits.battle_over(k, {"won": true, "fought": true, "lost": 0.0, "fallen": 0, "beaten": 4})
	_expect(k.money == money + 4 * int(world.bandits.loot) and k.guards == 10 and k.cargo.tuz == 100 and k.grudge == 0, "toza g'alaba nimadir oldi")
	Bandits.meet(k, 5)
	Bandits.battle_over(k, {"won": true, "fought": true, "lost": 0.2, "fallen": 5, "beaten": 4})
	_expect(k.cargo.tuz == 80 and k.guards == 8, "olib ketilgan yuk yoki yaralilar noto'g'ri: %d, %d" % [k.cargo.tuz, k.guards])
	Bandits.meet(k, 5)
	Bandits.battle_over(k, {"won": false, "fought": true, "lost": 0.6, "fallen": 0, "beaten": 1})
	_expect(k.cargo.tuz == 32 and k.grudge == 1, "mag'lubiyat noto'g'ri: %d" % k.cargo.tuz)
	k.guards = 1
	Bandits.hurt_men(k, 9)
	_expect(k.guards == 0, "qo'riqchilar noldan kam")


func _toll() -> void:
	var k := Karvon.new(world, 1)
	k.cargo.ipak = 10
	Deals.pay_toll(k)
	_expect(k.money == 1000 - 72, "tamg'a 3%% emas: %d" % (1000 - k.money))
	_expect(Deals.toll(k) == 0, "qog'oz borida yana soliq so'raldi")
	k.cargo.ipak = 20
	_expect(Deals.toll(k) == 72, "qog'oz ko'rsatilmagan yukni ham yopib ketdi")
	k.day += 11
	_expect(Deals.toll(k) == 144, "eskirgan qog'oz o'tib ketdi")


## Four dry days on three days of water: the old cistern or one skin saves.
func _water() -> void:
	var k := Karvon.new(world, 1)
	k.city = "buxoro"
	_expect(Road.preview(k, "qizilqum").thirst == 0, "sardoba bilan ham Qizilqumdan o'tib bo'lmadi")
	var well: float = world.map.wells.eski_sardoba
	world.map.wells.erase("eski_sardoba")
	_expect(Road.preview(k, "qizilqum").thirst == 1, "suvsiz ham Qizilqumdan bemalol o'tildi")
	k.skins = 1
	_expect(Road.preview(k, "qizilqum").thirst == 0, "mesh yordam bermadi")
	world.map.wells.eski_sardoba = well


## The chance on the screen is the chance that is rolled.
func _chances() -> void:
	for guards: int in [0, 3, 8]:
		var won := 0
		var shown := 0.0
		for i in 1500:
			var k := _on_road(i)
			k.guards = guards
			Bandits.meet(k, 5)
			Bandits.brace(k)
			shown = Bandits.win_chance(k)
			won += int(Bandits.fight(k))
		_expect(absf(won / 1500.0 - shown) < 0.04, "%d qo'riqchi: ko'rsatilgan %d%%, aslida %d%%" % [guards, shown * 100, won / 15])


## So is the danger of a road: preview() against what really happens.
func _risk() -> void:
	for road: String in ["shoh_yoli", "qum_yoli"]:
		var hit := 0
		var shown := 0.0
		for i in 900:
			var k := Karvon.new(world, i)
			k.news = []
			k.cargo.ipak = 8
			shown = Road.preview(k, road).risk / 100.0
			Road.depart(k, road)
			while k.state != Karvon.State.TOWN:
				if Road.next_day(k).has("attack"):
					hit += 1
					break
				if k.state == Karvon.State.EVENT: # keeps the other rules out of the measure
					k.event = {}
					k.state = Karvon.State.ROAD
		_expect(absf(hit / 900.0 - shown) < 0.05, "%s: ko'rsatilgan xavf %d%%, aslida %d%%" % [road, shown * 100, hit / 9])


## After any meeting, a chief's too, the road is quiet for a few days.
func _calm() -> void:
	for g in 60:
		var k := Karvon.new(world, g, true)
		k.flags.bahrom = true
		k.cargo.ipak = 10
		var last := -99
		for trip in 4:
			Road.depart(k, "qum_yoli")
			while k.state != Karvon.State.TOWN:
				if k.state == Karvon.State.ROAD:
					if Road.next_day(k).has("attack"):
						_expect(k.day - last >= int(world.risk.calm_days), "%d kunda yana hujum" % (k.day - last))
						last = k.day
				elif k.state == Karvon.State.EVENT: # keeps the other rules out of the measure
					k.event = {}
					k.state = Karvon.State.ROAD
				elif k.state == Karvon.State.WARNING:
					if g % 3 == 0:
						Bandits.dodge(k)
					else:
						Bandits.brace(k)
				elif g % 3 == 1:
					Bandits.pay(k)
				else:
					Bandits.fight(k)


## Off the roads the same rules hold: a month of walking across the open map.
func _wander() -> void:
	for g in 30:
		var k := Karvon.new(world, g)
		k.guards = 3
		Road.wander(k)
		for i in 30:
			var pos := Vector2(k.rng.randf_range(-2300, 2000), k.rng.randf_range(-1100, 1400))
			Road.day_at(k, pos, ["qarnob_qudugi"] if i % 7 == 6 else [])
			if k.state == Karvon.State.EVENT:
				Events.choose(k, 0)
				if k.event.has("offer"):
					Events.take_offer(k)
			if k.state == Karvon.State.WARNING:
				Bandits.brace(k)
				Bandits.fight(k)
			_expect(k.state == Karvon.State.ROAD and k.water >= 0.0 and k.money >= 0, "ochiq dunyoda o'yin to'xtab qoldi")
		Road.enter(k, "xiva")
		_expect(k.city == "xiva" and k.state == Karvon.State.TOWN and k.day >= 31, "ochiq dunyodan shaharga kirib bo'lmadi")
		_expect(k.flags.get("kirdi_qizilqum", 0) >= 1, "qaysi yerga kirgani eslab qolinmadi")


func _same_seed() -> void:
	_expect(_later(5, false) == _later(5, false), "bir xil boshlanish bir xil natija bermadi")


## Saved and loaded in the middle of anything, the game goes on the same, and
## no field of the journey is left out of the saved game.
func _save() -> void:
	for p: Dictionary in Karvon.new(world).get_property_list():
		if p.usage & PROPERTY_USAGE_SCRIPT_VARIABLE and not p.name in ["world", "rng"]:
			_expect(p.name in Karvon.SAVED, "saqlanmaydigan maydon: " + p.name)
	for g in 12:
		_expect(_later(g, true) == _later(g, false), "saqlab ochilgan o'yin boshqacha ketdi: %d" % g)


func _later(g: int, reload: bool) -> String:
	var k := Karvon.new(world, g, true)
	Market.buy(k, "qogoz", 15)
	Road.depart(k, "qum_yoli")
	var steps := 0
	while steps < 60:
		steps += 1
		if reload:
			k = Karvon.from_save(world, k.to_save())
		match k.state:
			Karvon.State.TOWN:
				Market.sell(k, "qogoz", 99)
				Market.buy(k, "gilam", 4)
				Road.depart(k, "qum_yoli")
			Karvon.State.ROAD:
				Road.next_day(k)
			Karvon.State.WARNING:
				Bandits.dodge(k)
			Karvon.State.BANDITS:
				Bandits.fight(k)
			Karvon.State.EVENT:
				if k.event.has("offer"):
					Events.take_offer(k)
				else:
					Events.choose(k, 0)
	return str([k.day, k.money, k.camels, k.guards, k.cargo, k.paid, k.rep, k.xp, k.news, k.orders, k.quests, k.water])


## Even with nothing left the caravan can work, trade and go on.
func _unlucky() -> void:
	for g in 20:
		var k := Karvon.new(world, g)
		k.money = 0
		k.camels = 2
		for trip in 6:
			Road.depart(k, Road.options(k)[0])
			while k.state != Karvon.State.TOWN:
				if k.state == Karvon.State.ROAD:
					Road.next_day(k)
				elif k.state == Karvon.State.EVENT:
					var list := Events.choices(k)
					Events.choose(k, range(list.size()).filter(func(i: int) -> bool: return list[i].open)[-1])
					if k.event.has("offer"):
						Events.take_offer(k)
				elif k.state == Karvon.State.WARNING:
					Bandits.brace(k)
				else:
					Bandits.pay(k)
			_expect(k.day < 200, "pulsiz karvon yo'lda qolib ketdi")
		k.work()
		_expect(k.money >= int(world.work.pay), "ishlab ham pul topilmadi")


# --- inside -----------------------------------------------------------------

## Every animal does what the caravanserai promises, and none is free money.
func _beasts() -> void:
	var k := Karvon.new(world, 5)
	k.money = 5000
	var room := k.capacity()
	var feed := k.feed()
	for kind in Beasts.KINDS:
		var spec: Dictionary = world.beasts[kind]
		var purse := k.money
		for i in int(spec.max) + 2:
			Beasts.buy(k, kind)
		_expect(k.beasts[kind] == int(spec.max), "%s chegaradan ko'p olindi" % kind)
		_expect(k.money == purse - int(spec.price) * int(spec.max), "%s puli noto'g'ri" % kind)
		room += int(spec.carries) * int(spec.max)
		_expect(k.capacity() == room, "%s ko'taradigan yuk qo'shilmadi" % kind)
		_expect(Beasts.resale(k, kind) < int(spec.price), "%s sotib foyda qilsa bo'ladi" % kind)
	_expect(k.feed() > feed and Beasts.thirst(k) > 1.0, "hayvonlar yemaydi yoki ichmaydi")
	_expect(Beasts.scouting(k) < 1.0, "ot xavfni kamaytirmadi")
	for z: Dictionary in world.map.zones:
		_expect(Beasts.pace(k, z) <= 1.0 and Beasts.pace(k, z) >= 0.4, "arava %s da noto'g'ri yuradi" % z.id)
	k.cargo.don = int(k.capacity() / world.goods.don.weight)
	_expect(not Beasts.sell(k, "arava"), "to'la arava yuki bilan sotildi")
	k.cargo.don = 0
	_expect(Beasts.sell(k, "arava") and Beasts.sell(k, "eshak") and Beasts.sell(k, "ot"), "bo'sh hayvon sotilmadi")
	var kept := Karvon.from_save(world, k.to_save())
	_expect(kept.beasts == k.beasts, "hayvonlar saqlanmadi")


## A guide costs money, lowers the risk, is kept in the save and leaves in town.
func _guide() -> void:
	var k := Karvon.new(world, 6)
	k.money = 10
	_expect(not Beasts.hire_guide(k, "qum_yoli"), "pulsiz yo'lboshchi yollandi")
	k.money = 1000
	k.cargo.ipak = 10
	var risk: int = Road.preview(k, "qum_yoli").risk
	var price := Beasts.guide_price(k, "qum_yoli")
	_expect(Beasts.hire_guide(k, "qum_yoli") and k.money == 1000 - price, "yo'lboshchi haqi noto'g'ri")
	_expect(Road.preview(k, "qum_yoli").risk < risk, "yo'lboshchi xavfni kamaytirmadi")
	_expect(Karvon.from_save(world, k.to_save()).guide == k.guide, "yo'lboshchi saqlanmadi")
	Road.enter(k, "buxoro")
	_expect(not Beasts.has_guide(k), "yo'lboshchi shaharda ham qoldi")
	k.flags.oytoldi = true
	_expect(Beasts.guide_price(k, "qum_yoli") == 0, "Oyto'ldi haq so'radi")


## The bazaar remembers its last days, and they look like its prices.
func _history() -> void:
	var k := Karvon.new(world, 9, true)
	for c: String in world.cities:
		for good: String in world.goods:
			var days: Array = k.history[c][good]
			_expect(days.size() == Market.MEMORY, "%s, %s: narx tarixi %d kun" % [c, good, days.size()])
			_expect(absf(Market.trend(k, c, good)) < 0.17, "%s, %s: birinchi kunning o'zida narx juda siljigan" % [c, good])
			for p: int in days:
				_expect(p > Market.usual(world, c, good) * 0.4 and p < Market.usual(world, c, good) * 1.7, "%s, %s: tarixda %d" % [c, good, p])
	var today := roundi(Market.price(k, "buxoro", "ipak"))
	k.pass_day()
	_expect(k.history.buxoro.ipak[-1] == today and k.history.buxoro.ipak.size() == Market.MEMORY, "o'tgan kun narxi yozilmadi")
	_expect(Karvon.from_save(world, k.to_save()).history == k.history, "narx tarixi saqlanmadi")


## The map knows through which towns one gets to a far one.
func _routes() -> void:
	var all: Array = world.cities.keys()
	_expect(Land.route(world.map, "samarqand", "xiva", all) == ["buxoro", "xiva"], "Samarqanddan Xivaga yo'l topilmadi")
	_expect(Land.route(world.map, "samarqand", "shahrisabz", all) == ["shahrisabz"], "qo'shni shaharga yo'l uzun")
	_expect(Land.route(world.map, "samarqand", "xiva", ["samarqand", "buxoro", "shahrisabz"]).is_empty(), "yopiq shaharga yo'l topildi")
	var book: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/xarita.json"))
	for id: String in world.map.places:
		_expect(book.places.has(id) and FileAccess.file_exists("res://assets/ui/xarita/%s.png" % book.places.get(id, {}).get("picture", "")), "xaritada rasmi yo'q: " + id)
		_short(id, book.places.get(id, {}).get("text", ""))


func _on_road(seed_value: int) -> Karvon:
	var k := Karvon.new(world, seed_value)
	k.money = 500
	k.city = "buxoro"
	for good: String in k.cargo:
		k.cargo[good] = 3
		k.paid[good] = 300
	Road.depart(k, "qizilqum")
	return k


func _expect(ok: bool, text: String) -> void:
	if not ok:
		if not failed or randf() < 0.05 or text.length() < 40:
			print("XATO: ", text)
		failed = true


## The board: every kind can be had, taken, done and lost, and what it says is
## true of the land.
func _board() -> void:
	var seen := {}
	for g in 60:
		var k := Karvon.new(world, g + 1)
		k.title = 1 + g % 4
		k.money = 5000
		k.camels = 40
		for id: String in world.map.places:
			k.places[id] = true
		var town := k.city
		Board.arrive(k)
		var list := Board.offers(k)
		_expect(list.size() >= 2 and list.size() <= 3, "taxtada %d ta" % list.size())
		for job: Dictionary in list.duplicate():
			seen[job.kind] = seen.get(job.kind, 0) + 1
			_expect("{" not in Loc.fill(Board.text(k, job), Board.slots(k, job)), "matnda bo'sh joy: " + job.kind)
			for pos: Vector2 in job.get("spots", []):
				_expect(Board.open_land(k, pos), "%s: joyi noto'g'ri" % job.kind)
			var money := k.money
			_expect(Board.take(k, job) and k.money == money - int(job.get("cost", 0)) and not job in Board.offers(k), "olinmadi: " + job.kind)
			money = k.money
			var held := k.jobs.size()
			match job.kind:
				"ov":
					_expect(Board.here(k, job.spots[0])[0] == job, "uya topilmadi")
					Board.raided(k, job, false)
					_expect(Board.here(k, job.spots[0]).is_empty(), "uyg'oq uyaga yana kirildi")
					Board.raided(k, job, true)
					Board.settle(k)
				"kuzatuv", "xat":
					Board.settle(k)
					_expect(k.jobs.size() == held, "yo'lga chiqmasdan haq to'landi")
					k.city = job.to
					Board.settle(k)
					k.city = town
				"qidiruv", "xazina":
					Board.found(k, job)
				"buyurtma":
					k.cargo[job.good] = 5
					_expect(Board.deliver(k, job) == 5 and k.cargo[job.good] == 0, "bo'lib topshirilmadi")
					k.cargo[job.good] = 500
					Board.deliver(k, job)
					_expect(job.done, "buyurtma tugamadi")
					Board.settle(k)
			_expect(k.jobs.size() == held - 1 and k.money >= money + int(job.pay), "haq to'lanmadi: " + job.kind)
	_expect(seen.size() == world.taxta.kinds.size() - 1, "taxtada chiqmagan tur bor: %s" % [seen.keys()])
	var k := Karvon.new(world, 3)
	k.title = 2
	Board.arrive(k)
	for job: Dictionary in Board.offers(k).duplicate():
		Board.take(k, job)
	var copy := Karvon.from_save(world, k.to_save())
	_expect(copy.jobs == k.jobs and copy.board == k.board, "taxta saqlanmadi")
	for i in 40:
		k.pass_day()
	_expect(k.jobs.is_empty() and not k.jobs_over.is_empty(), "muddati o'tgan topshiriq qoldi")
	# The guest is attacked once, and is lost with the battle
	k.jobs = [{"id": 1, "kind": "kuzatuv", "from": k.city, "to": "buxoro", "road": "shoh_yoli", "until": 999, "days": 9, "pay": 100, "done": false, "guest": 0, "size": 6}]
	k.jobs_over = []
	Road.wander(k)
	var fights := 0
	for i in 5:
		var out := Road.day_at(k, Vector2(-400, 300), [])
		if out.get("attack", false):
			fights += int(k.gang.size == 6)
			Bandits.battle_over(k, {"won": false, "fought": true, "lost": 0.1, "fallen": 0, "beaten": 0})
		k.event = {}
		k.state = Karvon.State.ROAD
	_expect(fights == 1 and k.jobs.is_empty() and k.jobs_over.size() == 1, "mehmon: %d hujum, %d topshiriq" % [fights, k.jobs.size()])


## The second caravan: earns in the long run, is robbed now and then, and the
## money that went in can always be had back.
func _second() -> void:
	var sums := {}
	for who: String in world.mulk.second.leaders:
		sums[who] = 0.0
		for g in 30:
			var k := Karvon.new(world, g + 1)
			k.title = 3
			k.money = 50000
			_expect(Second.ends(k).is_empty() and not Second.start(k, who, "buxoro", 15000), "saroysiz karvon yo'lga chiqdi")
			k.inns = {"samarqand": {"level": 1, "purse": 0, "store": {}, "paid": {}}, "buxoro": {"level": 1, "purse": 0, "store": {}, "paid": {}}}
			var worth := Ledger.worth(k)
			_expect(Second.start(k, who, "buxoro", 15000) and k.money == 35000 and Ledger.worth(k) == worth, "sarmoya yo'qoldi")
			_expect(not Second.start(k, who, "buxoro", 5000), "ikkita ikkinchi karvon")
			for i in 100:
				k.pass_day()
				for job: Dictionary in k.jobs:
					_expect(job.kind == "qaytar" and Board.open_land(k, job.spots[0]), "talangan karvonning joyi noto'g'ri")
			_expect(k.jobs.size() + k.jobs_over.size() == int(k.second.robbed), "talangan karvon xabari yo'q")
			_expect(int(k.second.rounds) >= 8, "karvon qatnamayapti")
			k.city = "xiva"
			_expect(Second.stop(k) == 0, "uzoqdan qaytarildi")
			k.city = "buxoro"
			sums[who] += Second.stop(k) - 15000
			_expect(k.second.is_empty(), "qaytarilgan karvon hali yo'lda")
	_expect(sums.norqul > 0.0, "ehtiyotkor boshliq foyda keltirmadi: %d" % (sums.norqul / 30.0))
