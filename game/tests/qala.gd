extends SceneTree
## The fort: does it feed itself, is it worth its price, is it never a money
## machine, and what happens when it is hungry or stormed?
##   godot --headless --path game -s tests/qala.gd

const GAMES := 8
const DAYS := 320

var world := Karvon.load_world()
var failed := false


func _init() -> void:
	_first_days()
	_hunger()
	_storms()
	_alone()
	_worth_it()
	print("NATIJA: ", "XATO BOR" if failed else "hammasi joyida")
	quit(1 if failed else 0)


func _expect(ok: bool, text: String) -> void:
	if not ok:
		failed = true
		print("XATO: ", text)


func _new(site := "qala_bog", step := 1, seed_value := 1) -> Karvon:
	var k := Karvon.new(world, seed_value)
	k.flags.region = 3
	k.flags.qala_hujjat = true
	k.title = 2
	k.money = 500000
	_expect(Fort.found(k, site), "qal'a qurilmadi")
	while k.fort.step < step:
		Fort.grow(k)
	return k


func _first_days() -> void:
	var k := Karvon.new(world, 1)
	k.money = 5000
	_expect(not Fort.found(k, "qala_bog"), "hujjatsiz qurildi")
	k.flags.qala_hujjat = true
	_expect(not Fort.found(k, "qala_bog"), "martabasiz qurildi")
	k.title = 2
	_expect(not Fort.found(k, "nurota") and Fort.found(k, "qala_bog") and k.money == 3800, "birinchi qadam")
	_expect(not Fort.found(k, "qala_sarob"), "ikkinchi qal'a qurildi")
	_expect(Fort.idle(k) == 2 and not Fort.put(k, "dehqon", 4) and not Fort.put(k, "kulol", 1), "odam qo'yish")
	_expect(not Fort.build(k, "temirchi") and Fort.build(k, "kulol") and Fort.hands(k, "kulol") == 1, "bino")
	_expect(Fort.call_family(k) and Fort.call_family(k) and not Fort.call_family(k), "bir kelishda ikki oila")
	var copy := Karvon.from_save(world, k.to_save())
	_expect(copy.fort == k.fort, "qal'a saqlanmadi")
	k.cargo.tuz = 20
	k.paid.tuz = 400
	_expect(Fort.leave(k, "tuz", 15) == 15 and Fort.stored(k, "tuz") == 15 and k.paid.tuz == 100, "omborga qoldirish")
	_expect(Fort.fetch(k, "tuz", 99) == 15 and Fort.stored(k, "tuz") == 0, "ombordan olish")


func _hunger() -> void:
	var k := _new("qala_sarob", 2)
	k.fort.people = 9
	k.fort.hands = {"kulol": 3}
	k.fort.built.kulol = 1
	for i in 12:
		k.pass_day()
	_expect(k.fort.people < 9 and k.fort.people >= 1 and Fort.idle(k) >= 0, "ochlik: %d kishi qoldi" % k.fort.people)
	_expect(Fort.news(k).any(func(n: Dictionary) -> bool: return n.what == "och"), "ochlik aytilmadi")
	k.fort.people = 1
	for i in 5:
		k.pass_day()
	_expect(k.fort.people == 1, "qal'a bo'shab qoldi")


## Guards and walls count; a rich and empty fort is stormed.
func _storms() -> void:
	for guards: int in [0, 6]:
		var held := 0
		var all := 0
		for g in 30:
			var k := _new("qala_zomin", 3, g + 1)
			k.fort.people = 20
			k.fort.built = {"dehqon": 3, "soqchi": 3, "kulol": 2}
			k.fort.hands = {"dehqon": 7, "soqchi": guards, "kulol": 5}
			for i in 120:
				var before: int = k.fort.people
				k.pass_day()
				for n: Dictionary in Fort.news(k):
					if n.what in ["himoya", "talandi"]:
						all += 1
						held += 1 if n.what == "himoya" else 0
					if n.what == "xavf":
						_expect(Fort.threat(k) == int(world.qala.warn), "chopar kech qoldi")
				_expect(Fort.idle(k) >= 0 and k.fort.people <= 20 and before - k.fort.people <= 4, "odam hisobi")
		print("  devor 3-qadam, %d soqchi: %d hujumdan %d tasi qaytarildi" % [guards, all, held])
		_expect(all > 90 and (held < all * 0.45 if guards == 0 else held > all * 0.62), "himoya kuchi")


## Left alone it neither dies nor swells.
func _alone() -> void:
	for site: String in world.qala.sites:
		var k := _new(site, 3)
		_keep(k)
		for i in 200:
			k.pass_day()
		print("  %s, 200 kun yolg'iz: %d kishi, xazina %d, ombor %d" % [site, k.fort.people, k.fort.purse, Fort.stored_all(k)])
		_expect(k.fort.people >= 5 and k.fort.purse < 60000, site + ": o'zi qolganda")


## A lord who comes by every eight days: when has it paid for itself, and what
## does it bring a day against a workshop of the same price?
func _worth_it() -> void:
	for site: String in world.qala.sites:
		var days := []
		var rates := []
		for g in GAMES:
			var k := Karvon.new(world, g + 1)
			k.flags.region = 3
			k.flags.qala_hujjat = true
			k.title = 3
			k.camels = 24
			k.money = 1000000
			var got := 0.0
			var spent := 0.0
			var paid_on := 0
			var last := 0.0
			Fort.found(k, site)
			for day in DAYS:
				k.pass_day()
				Fort.news(k)
				if day % 8:
					continue
				got += Fort.take_purse(k)
				k.money = 1000000
				_keep(k, 1.0 if day > 20 * int(k.fort.step) else 1e9)
				spent += 1000000 - k.money
				for good: String in k.cargo:
					got += k.cargo[good] * float(world.goods[good].price) * 0.9
					k.cargo[good] = 0
				if paid_on == 0 and day > 60 and got > spent:
					paid_on = day
				if day == DAYS - 96:
					last = got
			days.append(paid_on if paid_on > 0 else 999)
			rates.append((got - last) / 96.0)
			if g == 0:
				print("  %s: qadam %d, %d kishi, sarf %d, olindi %d" % [site, k.fort.step, k.fort.people, spent, got])
		days.sort()
		rates.sort()
		print("  %s: %d-kunda o'zini qopladi, oxirida kuniga %d tanga" % [site, days[GAMES / 2], rates[GAMES / 2]])
		_expect(days[GAMES / 2] > 90 and days[GAMES / 2] < 300, site + ": qoplash muddati")
		_expect(rates[GAMES / 2] > 500 and rates[GAMES / 2] < 2600, site + ": kunlik foyda")


## What a sensible lord does on a visit.
func _keep(k: Karvon, dear := 1.4) -> void:
	Fort.take_purse(k)
	if k.money > Fort.step_price(k) * dear:
		Fort.grow(k)
	for job: String in ["dehqon", "soqchi", "kulol", "toquvchi", "rastachi", "bogbon", "temirchi", "tabib"]:
		if Fort.open(k, job) and k.money > Fort.build_price(k, job) * 2 and Fort.hands_most(k, job) <= k.fort.people / 3:
			Fort.build(k, job)
	while Fort.call_family(k):
		pass
	k.fort.hands = {}
	while Fort.bread(k)[0] < Fort.bread(k)[1] + 1.0 and Fort.put(k, "dehqon", 1):
		pass
	while k.fort.step >= 2 and Fort.chance(k) < 0.75 and Fort.put(k, "soqchi", 1):
		if Fort.bread(k)[0] < Fort.bread(k)[1]:
			Fort.put(k, "dehqon", 1)
	var more := true
	while more and Fort.idle(k) > 0:
		more = false
		for job: String in ["toquvchi", "temirchi", "rastachi", "kulol", "bogbon", "tabib", "dehqon"]:
			more = Fort.put(k, job, 1) or more
	for good: String in ["polat", "gilam", "sopol", "meva"]:
		Fort.fetch(k, good, 999)
