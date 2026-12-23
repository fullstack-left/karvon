class_name TownScreen
extends Screen
## The town as five felt patches: bazaar, caravanserai, people, journal, road.
## On the right, what one hears: the next step, orders and news.


func _build() -> void:
	var people := game.tale.people()
	var row := Kit.row([], -6)
	var kinds := ["KatakBinafsha", "KatakYashil", "KatakNil", "KatakBinafsha"]
	var i := 0
	for t: Array in [
		["tarozi_oq", Loc.t("shahar.bozor"), func() -> void: game.open(MarketScreen.new(game)), ""],
		["tuya_oq", Loc.t("shahar.saroy"), func() -> void: game.open(CaravanScreen.new(game)), str(k.loads.size()) if k.freight.is_empty() and not k.loads.is_empty() else ""],
		["xabar_oq", Loc.t("shahar.odamlar"), _meet, str(people.size()) if not people.is_empty() else ""],
		["buyurtma_oq", Loc.t("shahar.kundalik"), func() -> void: game.open(JournalScreen.new(game)), str(k.points()) if k.points() > 0 else ""],
	]:
		row.add_child(_tile(kinds[i], t[0], t[1], t[2], t[3]))
		i += 1
	var road := Kit.button(Loc.t("shahar.yolga"), "TugmaSariq", func() -> void: game.open(MapScreen.new(game)), "xarita_qora", 118)
	road.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(Kit.wide(road, 1.35))
	row.custom_minimum_size.y = 172

	var talk := Kit.column([Kit.label(Loc.t("kundalik.keyingi"), "NomQora"), Kit.para(Story.journal(k), "MatnQora")], 8)
	if not people.is_empty():
		talk.add_child(Kit.row([Kit.icon("xabar_qora", 34), Kit.para(_who(people), "IzohQora")], 10))
	if int(k.flags.get("qarz", 0)) > 0:
		talk.add_child(Kit.label(Loc.t("shahar.qarz", {"n": Loc.number(k.flags.qarz)}), "IzohQora"))
	talk.add_child(HSeparator.new())
	for line in _heard():
		talk.add_child(Kit.row([Kit.icon(line[0] + "_qora", 34), Kit.para(line[1], "IzohQora")], 10))
	var roll := Kit.scroll(talk)
	var paper := Kit.panel("PanelOq", roll)
	paper.custom_minimum_size = Vector2(430, 0)
	paper.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	talk.resized.connect(func() -> void: roll.custom_minimum_size.y = minf(talk.size.y, size.y - 370.0)) # only as long as it needs
	var middle := Kit.row([Kit.space(), paper], 0)
	middle.mouse_filter = Control.MOUSE_FILTER_IGNORE
	frame(game.place_name(k.city), Kit.column([Kit.tall(middle), row], 4), purse(), false, true)


func _tile(kind: String, picture: String, title: String, press: Callable, badge: String) -> Button:
	var b := Kit.button("", kind, press)
	Kit.wide(b)
	var words := Kit.label(title, "Nom", HORIZONTAL_ALIGNMENT_CENTER)
	words.add_theme_font_size_override("font_size", 26)
	var inside := Kit.margins(Kit.column([Kit.icon(picture, 84), words], 0, BoxContainer.ALIGNMENT_CENTER), 10, 12, 10, 16)
	(inside.get_child(0).get_child(0) as Control).size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	inside.set_anchors_preset(Control.PRESET_FULL_RECT)
	_ignore(inside)
	b.add_child(inside)
	if badge != "":
		var mark := Kit.panel("Yorliq", Kit.label(badge, "Nom", HORIZONTAL_ALIGNMENT_CENTER))
		mark.custom_minimum_size = Vector2(56, 50)
		b.add_child(mark)
		mark.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT, Control.PRESET_MODE_MINSIZE, 8)
		_ignore(mark)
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
