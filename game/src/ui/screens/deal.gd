class_name DealScreen
extends Screen
## One good, one deal. Left, what its price has done lately and what other
## towns pay; right: buy or sell, how many, for how much and what is left.
## The slider changes only numbers, so a finger can stay on it.

var good := ""
var side := "ol"
var count := 1
var _slider: HSlider
var _count: Label
var _facts: VBoxContainer
var _go: Button
var _less: Button
var _more: Button


func _init(owner_game: Game, what: String, which := "") -> void:
	super(owner_game)
	good = what
	side = which if which != "" else ("sot" if Market.sellable(k, good) > 0 else "ol")
	count = _usual()


func _build() -> void:
	var most := _most()
	count = clampi(count, mini(1, most), most)
	var tabs: Array = []
	for s: Array in [["sot", "bozor.sotish"], ["ol", "bozor.olish"]]:
		var t := Kit.button(Loc.t(s[1]), "TugmaKul", func() -> void:
			side = s[0]
			count = _usual()
			refresh(), "", 62)
		t.toggle_mode = true
		t.set_pressed_no_signal(side == s[0])
		tabs.append(Kit.wide(t))
	_less = _step("kam_oq", -1)
	_more = _step("kop_oq", 1)
	_count = Kit.label("", "RaqamKattaQora", HORIZONTAL_ALIGNMENT_CENTER)
	_count.custom_minimum_size.x = 130
	_slider = HSlider.new()
	_slider.min_value = mini(1, most)
	_slider.max_value = maxi(most, 1)
	_slider.editable = most > 1
	_slider.value = count
	_slider.custom_minimum_size.y = 62
	_slider.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_slider.value_changed.connect(func(v: float) -> void:
		count = mini(int(v), most)
		_show())
	var all := Kit.button(Loc.t("bozor.hammasi"), "TugmaKul", func() -> void: _slider.value = most, "", 62)
	Kit.small(all, 24)
	all.disabled = most < 2
	_facts = Kit.column([], 4)
	_facts.custom_minimum_size.y = 128
	_go = Kit.button("", "", _trade, "tanga_oq", 88)
	var deal := Kit.column([
		Kit.row(tabs, 6), _why(),
		Kit.row([_less, _count, _more, Kit.wide(_slider), all], 10),
		_facts, Kit.row(_others(most) + [Kit.wide(_go)], 8)], 10)
	popup(k.world.goods[good].name, good, Loc.t("mol.senda", {"n": k.cargo[good]}), Kit.row([_prices(), VSeparator.new(), Kit.wide(deal)], 16), 1190)
	_show()


## The line of the last days and the same good elsewhere.
func _prices() -> Control:
	var now := Market.price(k, k.city, good)
	var days: Array = k.history[k.city][good].duplicate()
	days.append(roundi(now))
	var chart := Trend.new(days, Market.usual(k.world, k.city, good))
	chart.custom_minimum_size = Vector2(430, 196)
	var list := Kit.column([
		Kit.row([Kit.wide(Kit.label(game.place_name(k.city), "NomQora")), Trend.tag(Market.trend(k, k.city, good), 24)], 8), chart,
		Kit.small(Kit.label(Loc.t("bozor.boshqa"), "IzohQora"), 20)], 6)
	for c: String in k.open_cities():
		if c != k.city:
			var there := Market.estimate(k, c, good, k.day + 3)
			var tag := Trend.tag(there / now - 1.0, 22)
			tag.custom_minimum_size.x = 92
			list.add_child(Kit.row([Kit.wide(Kit.label(game.place_name(c), "MatnQora")), Kit.icon("tanga_qora", 28), Kit.label(Loc.number(roundi(there)), "NomQora"), tag], 8))
	return list


func _step(picture: String, by: int) -> Button:
	var b := Kit.button("", "TugmaNil", func() -> void: _slider.value = count + by, picture, 72)
	b.custom_minimum_size.x = 84
	b.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	b.add_theme_constant_override("icon_max_width", 40)
	return b


## The numbers for `count`, the only thing that moves with the slider.
func _show() -> void:
	var most := _most()
	var q := Market.quote(k, side, good, count)
	var selling := side == "sot"
	_count.text = str(count)
	_less.disabled = count <= 1
	_more.disabled = count >= most
	_go.text = Loc.letters(Loc.t("bozor.sotaman" if selling else "bozor.olaman", {"n": count}))
	_go.disabled = count < 1
	Kit.clear(_facts)
	var left: int = k.money + (q.total if selling else -q.total)
	var load: int = k.load_weight() + count * int(k.world.goods[good].weight) * (-1 if selling else 1)
	var row := Kit.row([], 14)
	for f: Array in [[Loc.t("bozor.olasan" if selling else "bozor.tolaysan"), Loc.number(q.total), "RaqamQora"],
			[Loc.t("bozor.qoladi"), Loc.number(left), "RaqamQora"], [Loc.t("bozor.yuk"), "%d/%d" % [load, k.capacity()], "RaqamQora"]] + ([[Loc.t("bozor.foydang"), Loc.signed(q.profit), "Foyda" if q.profit >= 0 else "Zarar"]] if selling else []):
		row.add_child(Kit.wide(Kit.column([Kit.small(Kit.label(f[0], "IzohQora"), 21), Kit.small(Kit.label(f[1], f[2]), 34)], -4)))
	_facts.add_child(row)
	_facts.add_child(Kit.label(_slope(q.total, most), "IzohQora"))


## What the number of units does to the price, or why there is nothing to do.
func _slope(total: int, most: int) -> String:
	if side == "sot":
		if most == 0:
			return Loc.t("bozor.bugun_olgan" if k.cargo[good] > 0 else "bozor.sotishga_yoq")
	elif not Market.in_stock(k, good):
		return Loc.t("bozor.sotmaydi")
	elif most == 0:
		return Loc.t("bozor.joy_yoq" if not k.has_room(good) else "bozor.pul_yoq")
	if count < 2:
		return Loc.t("mol." + good)
	var last: int = total - Market.quote(k, side, good, count - 1).total
	return Loc.t("bozor.tushadi" if side == "sot" else "bozor.oshadi", {
		"a": Market.sell_price(k, good) if side == "sot" else Market.buy_price(k, good), "b": last})


## Why the price is what it is, or the deal of the dallol.
func _why() -> Control:
	var reasons := Market.reasons(k, k.city, good)
	var text := Loc.t("bozor.oddiy_kun")
	var picture := "tarozi"
	if not reasons.is_empty():
		var r: Dictionary = reasons[-1] if reasons[-1].what == "buyurtma" else reasons[0]
		match r.what:
			"xabar":
				text = "%s %s" % [r.text, Loc.t("gacha", {"kun": r.until})]
				picture = "xabar"
			"buyurtma":
				text = Loc.t("bozor.buyurtma_sabab", {"n": r.units, "kun": r.until})
				picture = "buyurtma"
			_:
				text = Loc.t("bozor." + r.what, r)
	elif absf(Market.trend(k, k.city, good)) > 0.03:
		text = Loc.t("bozor.biroz_past" if Market.trend(k, k.city, good) < 0.0 else "bozor.biroz_baland")
	var box := Kit.row([Kit.icon(picture + "_qora", 42), Kit.para(text, "IzohQora")], 12)
	box.custom_minimum_size.y = 64
	if k.haggle.is_empty() and _most() > 0:
		box.add_child(Kit.small(Kit.button(Loc.t("bozor.qol"), "TugmaSariq", _haggle, "", 60), 24))
	elif k.haggle.get("good") == good and k.haggle.get("side") == side and k.haggle.won > 0:
		box.add_child(Kit.label("%d%%" % k.haggle.won, "Foyda"))
	return box


## Beside the big button: take back today's purchase, or buy on trust.
func _others(most: int) -> Array:
	var line: Array = []
	var bought: int = k.today.get(good, {}).get("units", 0)
	if side == "ol" and bought > 0:
		line.append(Kit.button(Loc.t("bozor.qaytar", {"n": bought}), "TugmaKul", func() -> void:
			Market.give_back(k, good, bought)
			count = _usual()
			refresh(), "", 88))
	if side == "ol" and Deals.credit_limit(k) > 0 and Market.may_buy(k, good) and most < _by_room():
		line.append(Kit.small(Kit.button(Loc.t("bozor.nasiya"), "TugmaYashil", _credit, "", 88), 26))
	return line


func _trade() -> void:
	var before := Tally.take(k)
	if side == "sot":
		Market.sell(k, good, count)
	else:
		Market.buy(k, good, count)
	Sound.any("tovush/tanga", 4, 0.9)
	close()
	game.tale.after(before)


func _credit() -> void:
	var n := _by_room()
	game.later(func() -> void:
		var i := await game.ask(Loc.t("nasiya.nom"), [{"who": "", "text": Loc.t("nasiya.soz", {
			"n": Loc.number(Deals.credit_limit(k)), "kun": int(k.world.credit.days), "p": roundi(k.world.credit.extra * 100)})}], [
			{"text": Loc.t("nasiya.olaman", {"mol": k.world.goods[good].name.to_lower()}), "kind": ""}, {"text": Loc.t("yoq_rahmat"), "kind": "TugmaKul"}])
		if i == 0:
			var before := Tally.take(k)
			Deals.buy_on_credit(k, good, n)
			await game.result(Loc.t("nasiya.nom"), Loc.t("nasiya.bor", {"n": Loc.number(k.credit.get("sum", 0)), "kun": k.credit.get("until", 0)}), before)
		refresh())


func _haggle() -> void:
	game.open(HaggleScreen.new(game, side, good, maxi(count, 1)))


## Everything is sold, but only one is bought before the player says more.
func _usual() -> int:
	return _most() if side == "sot" else mini(1, _most())


func _most() -> int:
	return Market.sellable(k, good) if side == "sot" else Market.affordable(k, good)


func _by_room() -> int:
	return int((k.capacity() - k.load_weight()) / k.world.goods[good].weight)
