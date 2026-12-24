class_name TownScreen
extends Screen
## The caravan on the square: what it has, and below it the bazaar, the
## caravanserai, people, the journal and the road. On the right, what one
## hears: the next step, orders and news.


func _build() -> void:
	var people := game.tale.people()
	var panel := CaravanPanel.new(game, game.place_name(k.city), [Kit.label(Loc.t("kun", {"n": k.day})), Kit.tag("tanga_oq", Loc.number(k.money)), Kit.three_lines(back)], [
		["savdo", Loc.t("shahar.bozor"), func() -> void: game.open(MarketScreen.new(game))],
		["saroy", Loc.t("shahar.saroy"), func() -> void: game.open(InnScreen.new(game)), str(k.loads.size()) if k.freight.is_empty() and not k.loads.is_empty() else ""],
		["ustaxona", Loc.t("mulk.qisqa"), func() -> void: game.open(MulkScreen.new(game)), _ready_here()],
		["odamlar", Loc.t("shahar.odamlar"), _meet, str(people.size()) if not people.is_empty() else ""],
		["kundalik", Loc.t("shahar.kundalik"), func() -> void: game.open(JournalScreen.new(game)), str(k.points()) if k.points() > 0 else ""],
	], [Loc.t("shahar.yolga"), func() -> void: game.open(MapScreen.new(game))], func(good: String) -> void: game.open(DealScreen.new(game, good)),
			{"ol": "savdo", "sot": "savdo", "yol": "tab"}.get(Nudge.want(k), ""))

	var talk := Kit.column([], 8)
	if k.title >= int(Board.book(k).from_title):
		talk.add_child(Kit.small(Kit.button(Loc.t("taxta.tugma", {"n": Board.offers(k).size()}), "", func() -> void: game.open(BoardScreen.new(game)), "buyurtma_oq", 72), 23))
	for piece: Control in [Kit.label(Loc.t("kundalik.keyingi"), "NomQora"), Kit.para(Story.journal(k), "MatnQora")]:
		talk.add_child(piece)
	if not people.is_empty():
		talk.add_child(Kit.row([Kit.icon("xabar_qora", 34), Kit.para(_who(people), "IzohQora")], 10))
	if int(k.flags.get("qarz", 0)) > 0:
		talk.add_child(Kit.label(Loc.t("shahar.qarz", {"n": Loc.number(k.flags.qarz)}), "IzohQora"))
	if k.title > 0 or int(k.flags.get("qarz", 0)) == 0:
		for w: Dictionary in Estate.wants(k).filter(func(w: Dictionary) -> bool: return w.have < w.need).slice(0, 1):
			talk.add_child(Kit.row([Kit.icon("tamga_qora", 34), Kit.para("%s. %s" % [Loc.t("mulk.keyingi", {"nom": k.world.mulk.titles[k.title + 1].name}), Loc.t("mulk.shart_" + w.what, {"a": Loc.number(w.have), "b": Loc.number(w.need)})], "IzohQora")], 10))
	talk.add_child(HSeparator.new())
	for line in _heard():
		talk.add_child(Kit.row([Kit.icon(line[0] + "_qora", 34), Kit.para(line[1], "IzohQora")], 10))
	var roll := Kit.scroll(talk)
	var paper := Kit.panel("PanelOq", roll)
	paper.custom_minimum_size.x = 400
	paper.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	talk.resized.connect(func() -> void: roll.custom_minimum_size.y = minf(talk.size.y, size.y - 90.0)) # only as long as it needs
	var all := Kit.margins(Kit.row([panel, Kit.space(), paper], 0), 14 + game.safe.x, 10, 14 + game.safe.y, 6)
	all.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(all)


## What waits for the caravan in this town: finished goods or the guests' money.
func _ready_here() -> String:
	var n := int(k.shops.get(k.city, {}).get("stock", 0.0))
	return str(n) if n > 0 else ("+" if int(k.inns.get(k.city, {}).get("purse", 0)) > 0 else "")


func _who(people: Array) -> String:
	if people.is_empty():
		return Loc.t("shahar.hech_kim")
	return ", ".join(people.map(func(id: String) -> String: return _speaker(id)))


## The one who begins the talk of this quest.
func _speaker(id: String) -> String:
	for line: Dictionary in game.talk.quests[id].say:
		if line.who != "" and line.who != "sanjar" and not (line.has("need") and not k.flags.get(line.need)):
			return game.talk.people[line.who].name
	return k.world.story.quests[id].title


func _meet() -> void:
	var people := game.tale.people()
	game.later(func() -> void:
		if people.is_empty():
			var said: Array = game.talk.towns[k.city]
			await game.say(game.place_name(k.city), [{"who": "", "text": said[(k.day + randi()) % said.size()]}])
		elif people.size() == 1:
			await game.tale.quest(people[0])
		else:
			var i := await game.ask(Loc.t("shahar.kim"), [{"who": "", "text": Loc.t("shahar.kim_izoh")}], people.map(func(id: String) -> Dictionary:
				return {"text": _speaker(id), "hint": k.world.story.quests[id].title, "kind": "TugmaNil"}))
			await game.tale.quest(people[i])
		refresh())


## Orders and news, the nearest first: [[picture, text]].
func _heard() -> Array:
	var list := []
	for c: String in Deals.known_orders(k):
		var o: Dictionary = k.orders[c]
		list.append(["buyurtma", Loc.t("buyurtma.bor", {
			"shahar": game.place_name(c), "n": o.units, "mol": k.world.goods[o.good].name.to_lower(), "kun": o.until})])
	for n: Dictionary in k.news:
		if n.known:
			list.append(["xabar", "%s %s" % [News.text(k, n), Loc.t("gacha", {"kun": n.until})]])
	if not k.freight.is_empty():
		list.append(["tuya", Loc.t("kira.bor", {"shahar": game.place_name(k.freight.to), "kun": k.freight.until, "n": Loc.number(k.freight.pay)})])
	if not k.credit.is_empty():
		list.append(["tanga", Loc.t("nasiya.bor", {"n": Loc.number(k.credit.sum), "kun": k.credit.until})])
	if Second.on(k):
		list.append(["tuya", Loc.t("mulk.ikkinchi_xabar", {"a": game.place_name(k.second.a), "b": game.place_name(k.second.b), "n": Loc.number(k.second.purse)})])
	if list.is_empty():
		list.append(["xabar", Loc.t("shahar.jim")])
	return list


func back() -> void:
	game.open(PauseScreen.new(game))
