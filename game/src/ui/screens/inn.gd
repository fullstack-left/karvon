class_name InnScreen
extends Screen
## The caravanserai: animals, guards and water skins to buy; other people's
## goods to carry, debts and, for an empty purse, work.


func _build() -> void:
	var w := k.world
	var cards := GridContainer.new()
	cards.columns = 3
	cards.add_theme_constant_override("h_separation", 6)
	cards.add_theme_constant_override("v_separation", 6)
	cards.add_child(_card("PanelBinafsha", "tuya", Loc.t("saroy.tuya"), k.camels, k.camels_max(), Loc.t("saroy.tuya_izoh", {"n": k.camel_carries()}), [
		[k.camel_price(), k.camels < k.camels_max() and k.money >= k.camel_price(), k.buy_camel],
		[roundi(w.camel.price * w.camel.resale), k.camels > 2 and k.load_weight() <= k.capacity() - k.camel_carries(), k.sell_camel]]))
	for kind: String in ["eshak", "ot", "arava"]:
		var spec := Beasts.spec(k, kind)
		cards.add_child(_card("PanelBinafsha", kind, spec.name, k.beasts[kind], int(spec.max), Loc.t("saroy.%s_izoh" % kind, {"n": int(spec.carries)}), [
			[int(spec.price), Beasts.may_buy(k, kind), Beasts.buy.bind(k, kind)],
			[Beasts.resale(k, kind), Beasts.may_sell(k, kind), Beasts.sell.bind(k, kind)]]))
	cards.add_child(_card("PanelNil", "qoriqchi", Loc.t("saroy.qoriqchi"), k.guards, 0, Loc.t("saroy.qoriqchi_izoh", {"n": int(w.guard.wage)}), [
		[int(w.guard.price), k.money >= int(w.guard.price), k.hire_guard]]))
	cards.add_child(_card("PanelNil", "suv", Loc.t("saroy.mesh"), k.skins, int(w.water.skins_max), Loc.t("saroy.mesh_izoh", {"n": roundi(k.water_room())}), [
		[int(w.water.skin_price), k.skins < int(w.water.skins_max) and k.money >= int(w.water.skin_price), k.buy_skin]]))

	var side := Kit.column([_freight(), HSeparator.new(), _debt_or_work()], 12)
	var paper := Kit.panel("PanelOq", Kit.scroll(side))
	paper.custom_minimum_size.x = 316
	var sum := Kit.row([Kit.icon("tuya_oq", 40), Kit.wide(Kit.small(Kit.label(Loc.t("saroy.jami", {
		"n": k.load_weight(), "max": k.capacity(), "yem": k.feed() + k.wages()}), "Izoh"), 24))], 12)
	var left := Kit.column([Kit.tall(cards), sum], 6)
	frame(Loc.t("shahar.saroy"), Kit.row([Kit.wide(left), Kit.tall(paper)], 12), purse())


## `actions`: buying first, then selling: [price, open, what it does].
func _card(kind: String, picture: String, title: String, count: int, most: int, text: String, actions: Array) -> Control:
	var buttons := Kit.row([], 2)
	for a: Array in actions:
		var first := buttons.get_child_count() == 0
		var b := Kit.button(Loc.t("saroy.olaman" if first else "saroy.sotaman", {"n": a[0]}), "TugmaSariq" if first else "TugmaKul", _do.bind(a[2]), "", 60)
		Kit.fit(Kit.small(b, 19), 86.0 if actions.size() > 1 else 240.0)
		b.add_theme_constant_override("h_separation", 0)
		b.disabled = not a[1]
		buttons.add_child(Kit.wide(b))
	var info := Kit.small(Kit.para(text, "Izoh"), 20)
	info.vertical_alignment = VERTICAL_ALIGNMENT_TOP
	var pocket := PanelContainer.new()
	pocket.add_theme_stylebox_override("panel", Kit.pocket())
	pocket.add_child(Kit.picture(picture, 70))
	pocket.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	var words := Kit.column([Kit.row([Kit.wide(Kit.fit(Kit.small(Kit.label(title, "Nom"), 26), 90.0)), Kit.small(Kit.label("%d/%d" % [count, most] if most > 0 else str(count), "Nom"), 25)], 4), info], 0)
	return Kit.tall(Kit.wide(Kit.panel(kind, Kit.column([Kit.tall(Kit.row([pocket, Kit.wide(words)], 12)), buttons], 6))))


## Somebody's goods for another town.
func _freight() -> Control:
	var list := Kit.column([Kit.fit(Kit.label(Loc.t("kira.nom"), "NomQora"), 280.0)], 8)
	if not k.freight.is_empty():
		list.add_child(Kit.para(Loc.t("kira.bor", {"shahar": game.place_name(k.freight.to), "kun": k.freight.until, "n": Loc.number(k.freight.pay)}), "MatnQora"))
		return list
	if k.loads.is_empty():
		list.add_child(Kit.para(Loc.t("kira.yoq"), "IzohQora"))
	for i in k.loads.size():
		var f: Dictionary = k.loads[i]
		var fits: bool = k.load_weight() + f.weight <= k.capacity()
		var take := Kit.small(Kit.button(Loc.t("kira.olaman"), "TugmaSariq", _do.bind(Deals.take_load.bind(k, i)), "", 60), 26)
		take.disabled = not fits
		list.add_child(Kit.para(Loc.t("kira.taklif", {
			"shahar": game.place_name(f.to), "n": f.weight, "haq": Loc.number(f.pay), "kun": f.until}) + ("" if fits else " " + Loc.t("kira.joy_yoq")), "IzohQora"))
		list.add_child(take)
	return list


func _debt_or_work() -> Control:
	if not k.credit.is_empty():
		var pay := Kit.small(Kit.button(Loc.t("nasiya.tolayman", {"n": Loc.number(k.credit.sum)}), "", _do.bind(Deals.pay_credit.bind(k)), "", 64), 26)
		pay.disabled = k.money < k.credit.sum
		return Kit.column([Kit.fit(Kit.label(Loc.t("nasiya.nom"), "NomQora"), 280.0), Kit.para(Loc.t("nasiya.muddat", {"kun": k.credit.until}), "IzohQora"), pay], 8)
	return Kit.column([Kit.fit(Kit.label(Loc.t("ish.nom"), "NomQora"), 280.0),
		Kit.para(Loc.t("ish.izoh", {"kun": int(k.world.work.days), "n": int(k.world.work.pay)}), "IzohQora"),
		Kit.small(Kit.button(Loc.t("ish.qilaman"), "TugmaKul", _work, "", 64), 26)], 8)


func _do(action: Callable) -> void:
	action.call()
	refresh()


func _work() -> void:
	game.later(func() -> void:
		var before := Tally.take(k)
		k.work()
		await game.result(Loc.t("ish.nom"), Loc.t("ish.boldi"), before)
		game.tale.after(before)
		game.save()
		refresh())
