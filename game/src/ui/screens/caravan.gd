class_name CaravanScreen
extends Screen
## The caravanserai: camels, guards, water skins, other people's goods, debts
## and, for an empty purse, work.


func _build() -> void:
	var w := k.world
	var cards := GridContainer.new()
	cards.columns = 3
	cards.add_theme_constant_override("h_separation", 6)
	cards.add_theme_constant_override("v_separation", 4)
	cards.add_child(_card("PanelYashil", "tuya_oq", Loc.t("karvon.tuya", {"n": k.camels, "max": k.camels_max()}),
			Loc.t("karvon.tuya_izoh", {"n": int(k.capacity() / k.camels), "yem": k.feed()}), [
		[Loc.t("karvon.olaman", {"n": k.camel_price()}), k.camels < k.camels_max() and k.money >= k.camel_price(), func() -> void: k.buy_camel()],
		[Loc.t("karvon.sotaman", {"n": roundi(w.camel.price * w.camel.resale)}), k.camels > 2 and k.load_weight() <= (k.camels - 1) * k.capacity() / k.camels, func() -> void: k.sell_camel()]]))
	cards.add_child(_card("PanelNil", "qoriqchi_oq", Loc.t("karvon.qoriqchi", {"n": k.guards}),
			Loc.t("karvon.qoriqchi_izoh", {"n": int(w.guard.wage)}), [
		[Loc.t("karvon.yolla", {"n": int(w.guard.price)}), k.money >= int(w.guard.price), func() -> void: k.hire_guard()]]))
	cards.add_child(_card("PanelBinafsha", "suv_oq", Loc.t("karvon.mesh", {"n": k.skins, "max": int(w.water.skins_max)}),
			Loc.t("karvon.mesh_izoh", {"n": roundi(k.water_room())}), [
		[Loc.t("karvon.olaman", {"n": int(w.water.skin_price)}), k.skins < int(w.water.skins_max) and k.money >= int(w.water.skin_price), func() -> void: k.buy_skin()]]))

	var work := Kit.column([], 10)
	work.add_child(Kit.label(Loc.t("kira.nom"), "NomQora"))
	if not k.freight.is_empty():
		work.add_child(Kit.para(Loc.t("kira.bor", {"shahar": game.place_name(k.freight.to), "kun": k.freight.until, "n": Loc.number(k.freight.pay)}), "MatnQora"))
	elif k.loads.is_empty():
		work.add_child(Kit.para(Loc.t("kira.yoq"), "MatnQora"))
	for i in k.loads.size():
		if not k.freight.is_empty():
			break
		var f: Dictionary = k.loads[i]
		var fits: bool = k.load_weight() + f.weight <= k.capacity()
		var take := Kit.button(Loc.t("kira.olaman"), "TugmaSariq", _do.bind(func() -> void: Deals.take_load(k, i)), "", 60)
		take.add_theme_font_size_override("font_size", 26)
		take.disabled = not fits
		work.add_child(Kit.row([Kit.icon("buyurtma_qora", 44), Kit.para(Loc.t("kira.taklif", {
			"shahar": game.place_name(f.to), "n": f.weight, "haq": Loc.number(f.pay), "kun": f.until}) + ("" if fits else " " + Loc.t("kira.joy_yoq")), "IzohQora"), take], 12))
	var money := Kit.column([], 10)
	if not k.credit.is_empty():
		money.add_child(Kit.label(Loc.t("nasiya.nom"), "NomQora"))
		var pay := Kit.button(Loc.t("nasiya.tolayman", {"n": Loc.number(k.credit.sum)}), "", _do.bind(func() -> void: Deals.pay_credit(k)), "", 64)
		pay.disabled = k.money < k.credit.sum
		pay.add_theme_font_size_override("font_size", 26)
		money.add_child(Kit.para(Loc.t("nasiya.muddat", {"kun": k.credit.until}), "IzohQora"))
		money.add_child(pay)
	else:
		money.add_child(Kit.label(Loc.t("ish.nom"), "NomQora"))
		money.add_child(Kit.para(Loc.t("ish.izoh", {"kun": int(w.work.days), "n": int(w.work.pay)}), "IzohQora"))
		var go := Kit.button(Loc.t("ish.qilaman"), "TugmaKul", _work, "", 64)
		go.add_theme_font_size_override("font_size", 26)
		money.add_child(go)
	var low := Kit.row([Kit.tall(Kit.wide(Kit.panel("PanelOq", work), 1.7)), Kit.tall(Kit.wide(Kit.panel("PanelOq", money)))], 12)
	frame(Loc.t("shahar.saroy"), Kit.column([cards, Kit.tall(low)], 8), purse())


## [text, open, action] for each button.
func _card(kind: String, picture: String, title: String, text: String, actions: Array) -> Control:
	var buttons := Kit.row([], 8)
	for a: Array in actions:
		var b := Kit.button(a[0], "TugmaSariq" if buttons.get_child_count() == 0 else "TugmaKul", _do.bind(a[2]), "", 64)
		b.add_theme_font_size_override("font_size", 25)
		b.disabled = not a[1]
		buttons.add_child(Kit.wide(b))
	var info := Kit.para(text, "Izoh")
	info.custom_minimum_size.y = 62
	return Kit.wide(Kit.panel(kind, Kit.column([Kit.row([Kit.icon(picture, 66), Kit.label(title, "Nom")], 14), info, buttons], 6)))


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
