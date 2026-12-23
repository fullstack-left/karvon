class_name MarketScreen
extends Screen
## The bazaar. Left: five goods with today's price beside the usual one.
## Right: how many, for how much, and what it earns. Three taps to trade.

const GOODS := ["tuz", "qogoz", "gilam", "moyna", "ipak"]
const KINDS := ["KatakBinafsha", "KatakNil", "KatakBinafsha", "KatakNil", "KatakBinafsha"]

var good := ""
var side := "ol"
var count := 1


func _init(owner_game: Game) -> void:
	super(owner_game)
	for g: String in GOODS: # open on what there is to sell
		if Market.sellable(k, g) > 0 and (good == "" or k.cargo[g] * k.world.goods[g].price > k.cargo[good] * k.world.goods[good].price):
			good = g
			side = "sot"
	if good == "":
		good = "qogoz"
	count = _usual()


func _build() -> void:
	var tiles := GridContainer.new()
	tiles.columns = 3
	tiles.add_theme_constant_override("h_separation", -8)
	tiles.add_theme_constant_override("v_separation", -12)
	for i in GOODS.size():
		tiles.add_child(_tile(GOODS[i], KINDS[i]))
	tiles.add_child(_caravan())
	var paper := Kit.panel("PanelOq", _deal())
	paper.custom_minimum_size.x = 494
	frame(Loc.t("bozor.nom", {"shahar": game.place_name(k.city)}), Kit.row([Kit.tall(Kit.wide(tiles)), paper], 16), purse())


func _tile(id: String, kind: String) -> Button:
	var chosen := id == good
	var dark := "Qora" if chosen else ""
	var now := Market.price(k, k.city, id)
	var usual := Market.usual(k.world, k.city, id)
	var b := Kit.button("", kind, func() -> void:
		good = id
		side = "sot" if Market.sellable(k, id) > 0 else "ol"
		count = _usual()
		refresh())
	b.toggle_mode = true
	b.set_pressed_no_signal(chosen)
	b.z_index = int(chosen)
	Kit.tall(Kit.wide(b))
	var head: Array = [Kit.icon(id + ("_qora" if chosen else "_oq"), 100), Kit.space()]
	if k.cargo[id] > 0:
		var badge := Kit.panel("Yorliq", Kit.column([
			Kit.label(str(k.cargo[id]), "Nom", HORIZONTAL_ALIGNMENT_CENTER), Kit.label(Loc.t("bozor.senda"), "Izoh", HORIZONTAL_ALIGNMENT_CENTER)], -10))
		badge.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		head.append(badge)
	var price: Array = [Kit.wide(Kit.label(Loc.number(roundi(now)), "Raqam" + dark))]
	var note := Loc.t("bozor.odatdagidek")
	if absf(now / usual - 1.0) > 0.04:
		note = Loc.t("bozor.odatda", {"n": roundi(usual)})
		var arrow := Kit.icon("oshdi_oq" if now > usual else "tushdi_oq", 46)
		arrow.modulate = Kit.RED if chosen else Kit.YELLOW
		price.append(arrow)
	var wanted := Market.wanted(k, k.city, id)
	if wanted > 0:
		note = Loc.t("bozor.buyurtma", {"n": wanted})
	var inside := Kit.margins(Kit.column([Kit.row(head), Kit.label(k.world.goods[id].name, "Nom" + dark), Kit.row(price), Kit.label(note, "Izoh" + dark)],
			-4, BoxContainer.ALIGNMENT_CENTER), 20, 16, 18, 20)
	inside.set_anchors_preset(Control.PRESET_FULL_RECT)
	_ignore(inside)
	b.add_child(inside)
	return b


func _caravan() -> Button:
	var b := Kit.button("", "KatakYashil", func() -> void: game.open(CaravanScreen.new(game)))
	Kit.tall(Kit.wide(b))
	var inside := Kit.margins(Kit.column([Kit.icon("tuya_oq", 100), _small(Loc.t("shahar.saroy")), Kit.para(Loc.t("bozor.saroy_izoh"), "Izoh")],
			-4, BoxContainer.ALIGNMENT_CENTER), 20, 16, 18, 20)
	inside.get_child(0).get_child(0).size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	inside.set_anchors_preset(Control.PRESET_FULL_RECT)
	_ignore(inside)
	b.add_child(inside)
	return b


func _two_lines(text: String) -> Label:
	var l := Kit.para(text, "IzohQora")
	l.max_lines_visible = 3
	l.add_theme_font_size_override("font_size", 19 if text.length() > 62 else 22)
	return l


func _small(text: String) -> Label:
	var l := Kit.label(text, "Nom")
	l.add_theme_font_size_override("font_size", 30)
	return l


func _deal() -> Control:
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
	var body: Array = [Kit.row(tabs, 6), _why()]
	var steps: Array = []
	for step: Array in [["kam_oq", -1], ["kop_oq", 1]]:
		var b := Kit.button("", "TugmaNil", _set_count.bind(count + step[1]), step[0], 78)
		b.custom_minimum_size.x = 92
		b.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
		b.add_theme_constant_override("icon_max_width", 44)
		b.disabled = count + step[1] < 1 or count + step[1] > most
		steps.append(b)
	body.append(Kit.row([steps[0], Kit.wide(Kit.label(str(count), "RaqamKattaQora", HORIZONTAL_ALIGNMENT_CENTER)), steps[1]]))
	var quick: Array = []
	for n: int in [5, 10, 15, most]:
		var all := quick.size() == 3
		var q := Kit.button(Loc.t("bozor.hammasi") if all else str(n), "TugmaKul", _set_count.bind(n), "", 58)
		q.toggle_mode = true
		q.set_pressed_no_signal(count == n and most > 0 and (all or n != most))
		q.disabled = n > most or most < 1
		quick.append(Kit.wide(q))
	body.append(Kit.row(quick, 6))
	body.append(_sums(most))
	body.append(_buttons(most))
	return Kit.column(body, 6)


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
				text = Loc.t("bozor." + r.what)
	var box := Kit.row([Kit.icon(picture + "_qora", 42), _two_lines(text)], 12)
	box.custom_minimum_size.y = 64
	if k.haggle.is_empty() and _most() > 0:
		var hand := Kit.button(Loc.t("bozor.qol"), "TugmaSariq", _haggle, "", 58)
		hand.add_theme_font_size_override("font_size", 22)
		box.add_child(hand)
	elif k.haggle.get("good") == good and k.haggle.get("side") == side and k.haggle.won > 0:
		box.add_child(Kit.label("%d%%" % k.haggle.won, "Foyda"))
	return box


func _sums(most: int) -> Control:
	var q := Market.quote(k, side, good, count)
	var left: Array = []
	var right: Array = []
	var slope := " "
	if side == "sot":
		left = [Kit.label(Loc.t("bozor.olasan"), "MatnQora"), Kit.label(Loc.number(q.total), "RaqamQora")]
		right = [Kit.label(Loc.t("bozor.foydang"), "MatnQora"), Kit.label(Loc.signed(q.profit), "Foyda" if q.profit >= 0 else "Zarar")]
		if count > 1:
			var last: int = q.total - Market.quote(k, side, good, count - 1).total
			slope = Loc.t("bozor.tushadi", {"a": Market.sell_price(k, good), "b": last})
		elif most == 0:
			slope = Loc.t("bozor.bugun_olgan" if k.cargo[good] > 0 else "bozor.sotishga_yoq")
	else:
		left = [Kit.label(Loc.t("bozor.tolaysan"), "MatnQora"), Kit.label(Loc.number(q.total), "RaqamQora")]
		var best := _best_town()
		right = [Kit.label(Loc.t("bozor.taxmin", {"shahar": game.place_name(best[0])}), "MatnQora"), Kit.label(Loc.number(best[1]), "RaqamQora")]
		if not Market.in_stock(k, good):
			slope = Loc.t("bozor.sotmaydi")
		elif most == 0:
			slope = Loc.t("bozor.joy_yoq" if not k.has_room(good) else "bozor.pul_yoq")
		elif count > 1:
			var last: int = q.total - Market.quote(k, side, good, count - 1).total
			slope = Loc.t("bozor.oshadi", {"a": Market.buy_price(k, good), "b": last})
	return Kit.tall(Kit.column([Kit.label(slope, "IzohQora"), Kit.row([Kit.wide(Kit.column(left, -10)), Kit.wide(Kit.column(right, -10))])], 2, BoxContainer.ALIGNMENT_CENTER))


## Where this good usually sells best, one unit, with the news one knows.
func _best_town() -> Array:
	var best := ["", 0]
	for c: String in k.open_cities():
		if c != k.city:
			var p := roundi(Market.estimate(k, c, good, k.day + 3) * (1.0 - k.world.market.seller_cut))
			if p > best[1]:
				best = [c, p]
	return best


func _buttons(most: int) -> Control:
	var line: Array = []
	var bought: int = k.today.get(good, {}).get("units", 0)
	if side == "ol" and bought > 0:
		var undo := Kit.button(Loc.t("bozor.qaytar", {"n": bought}), "TugmaKul", func() -> void:
			Market.give_back(k, good, bought)
			count = _usual()
			refresh(), "", 84)
		line.append(undo)
	var limit := Deals.credit_limit(k)
	if side == "ol" and limit > 0 and Market.may_buy(k, good) and most < _by_room():
		var trust := Kit.button(Loc.t("bozor.nasiya"), "TugmaYashil", _credit, "", 84)
		trust.add_theme_font_size_override("font_size", 26)
		line.append(trust)
	var go := Kit.button(Loc.t("bozor.sotaman" if side == "sot" else "bozor.olaman", {"n": count}), "", _trade, "tanga_oq", 84)
	go.disabled = count < 1
	line.append(Kit.wide(go))
	return Kit.row(line, 8)


func _trade() -> void:
	var before := Tally.take(k)
	if side == "sot":
		Market.sell(k, good, count)
	else:
		Market.buy(k, good, count)
	Sound.any("tovush/tanga", 4, 0.9)
	count = _usual()
	refresh()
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


func _set_count(n: int) -> void:
	count = clampi(n, 0, _most())
	refresh()


## Everything is sold, but only one is bought before the player says more.
func _usual() -> int:
	return _most() if side == "sot" else mini(1, _most())


func _most() -> int:
	return Market.sellable(k, good) if side == "sot" else Market.affordable(k, good)


func _by_room() -> int:
	return int((k.capacity() - k.load_weight()) / k.world.goods[good].weight)


func _ignore(node: Control) -> void:
	node.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for child in node.get_children():
		if child is Control:
			_ignore(child)
