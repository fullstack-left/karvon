class_name TownScreen
extends Screen
## The town as five felt patches: bazaar, caravanserai, people, journal, road.
## On the right, what one hears: the next step, orders and news.


func _build() -> void:
	var c := game.place_name(k.city)
	var tiles := GridContainer.new()
	tiles.columns = 2
	tiles.add_theme_constant_override("h_separation", -8)
	tiles.add_theme_constant_override("v_separation", -12)
	var people := game.tale.people()
	var kinds := ["KatakBinafsha", "KatakYashil", "KatakNil", "KatakBinafsha"]
	var i := 0
	for t: Array in [
		["tarozi_oq", Loc.t("shahar.bozor"), Loc.t("shahar.bozor_izoh"), func() -> void: game.open(MarketScreen.new(game)), ""],
		["tuya_oq", Loc.t("shahar.saroy"), Loc.t("shahar.saroy_izoh", {"n": k.camels, "q": k.guards}), func() -> void: game.open(CaravanScreen.new(game)), str(k.loads.size()) if k.freight.is_empty() and not k.loads.is_empty() else ""],
		["xabar_oq", Loc.t("shahar.odamlar"), _who(people), _meet, str(people.size()) if not people.is_empty() else ""],
		["buyurtma_oq", Loc.t("shahar.kundalik"), Loc.t("shahar.kundalik_izoh"), func() -> void: game.open(JournalScreen.new(game)), str(k.points()) if k.points() > 0 else ""],
	]:
		tiles.add_child(_tile(kinds[i], t[0], t[1], t[2], t[3], t[4]))
		i += 1
	var left := Kit.column([Kit.tall(tiles), Kit.button(Loc.t("shahar.yolga"), "TugmaSariq", func() -> void: game.open(MapScreen.new(game)), "xarita_qora", 92)], 8)

	var talk := Kit.column([Kit.label(Loc.t("kundalik.keyingi"), "NomQora")], 12)
	talk.add_child(Kit.para(Story.journal(k), "MatnQora"))
	if int(k.flags.get("qarz", 0)) > 0:
		talk.add_child(Kit.label(Loc.t("shahar.qarz", {"n": Loc.number(k.flags.qarz)}), "IzohQora"))
	talk.add_child(HSeparator.new())
	talk.add_child(Kit.label(Loc.t("shahar.gaplar"), "NomQora"))
	for line in _heard():
		talk.add_child(Kit.row([Kit.icon(line[0] + "_qora", 38), Kit.para(line[1], "IzohQora")], 12))
	var paper := Kit.panel("PanelOq", Kit.scroll(talk))
	paper.custom_minimum_size.x = 500
	frame(c, Kit.row([Kit.wide(left), paper], 16), purse(), false)


func _tile(kind: String, picture: String, title: String, text: String, press: Callable, badge: String) -> Button:
	var b := Kit.button("", kind, press)
	Kit.tall(Kit.wide(b))
	var head: Array = [Kit.icon(picture, 92), Kit.space()]
	if badge != "":
		var mark := Kit.panel("Yorliq", Kit.label(badge, "Nom", HORIZONTAL_ALIGNMENT_CENTER))
		mark.custom_minimum_size = Vector2(62, 54)
		mark.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		head.append(mark)
	var info := Kit.para(text, "Izoh")
	info.max_lines_visible = 2
	var inside := Kit.margins(Kit.column([Kit.row(head), Kit.label(title, "Nom"), info], 0, BoxContainer.ALIGNMENT_CENTER), 24, 16, 22, 20)
	inside.set_anchors_preset(Control.PRESET_FULL_RECT)
	_ignore(inside)
	b.add_child(inside)
	return b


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
	if list.is_empty():
		list.append(["xabar", Loc.t("shahar.jim")])
	return list


func _ignore(node: Control) -> void:
	node.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for child in node.get_children():
		if child is Control:
			_ignore(child)


func back() -> void:
	game.open(PauseScreen.new(game))
