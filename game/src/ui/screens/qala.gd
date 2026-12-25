class_name QalaScreen
extends MulkScreen
## One's own fort: how far it has grown, who works there and what waits in its
## store. On the left one sees it from in front of the gate.

const PAGES := ["qala", "kasblar"]

static var page := 0


func _build() -> void:
	game.world.forts.know(k)
	game.world.forts.show_gate(k.fort.site)
	var tabs := Kit.row([], 6)
	for i in PAGES.size():
		var b := Kit.button(Loc.t("qala.bet_" + PAGES[i]), "TugmaKul", func() -> void:
			page = i
			refresh(), "", 60)
		Kit.fit(Kit.small(b, 24), 240.0)
		b.toggle_mode = true
		b.set_pressed_no_signal(i == page)
		tabs.add_child(Kit.wide(b))
	var paper := Kit.panel("PanelOq", Kit.scroll(Kit.margins(call("_" + PAGES[page]), 4, 0, 10, 0)))
	paper.custom_minimum_size.x = WIDE
	frame(game.place_name(k.fort.site), Kit.row([Kit.space(), Kit.column([tabs, Kit.tall(paper)], 6)], 0), purse(), true, true)


func _qala() -> Control:
	var spec := Fort.step(k)
	var steps: Array = k.world.qala.steps
	var list := Kit.column([_head("saroy", spec.name, k.fort.step, steps.size(), spec.text)], 10)
	list.add_child(_bar(Loc.t("qala.odam", {"n": k.fort.people, "max": int(spec.homes)}), k.fort.people, spec.homes))
	var bread := Fort.bread(k)
	list.add_child(_bar(Loc.t("qala.non", {"n": int(k.fort.food), "farq": Loc.signed(roundi(bread[0] - bread[1]))}), k.fort.food, Fort.food_room(k)))
	if int(k.fort.raid) > 0:
		list.add_child(_bar(Loc.t("qala.himoya_kuchi", {"p": roundi(Fort.chance(k) * 100.0), "n": Fort.raid_size(k)}), Fort.chance(k), 1.0))
	var feed := Kit.button(Loc.t("qala.non_ber", {"n": k.cargo.don}), "TugmaKul", _do.bind(Fort.feed.bind(k, 9999)), "", 66)
	feed.disabled = k.cargo.don < 1 or k.fort.food > Fort.food_room(k) - 1.0
	var family := Kit.button(Loc.t("qala.oila_chaqir", {"n": int(k.world.qala.family)}), "TugmaNil", _do.bind(Fort.call_family.bind(k), "tovush/qongiroq_kichik_1"), "", 66)
	family.disabled = not Fort.may_call(k)
	list.add_child(Kit.row([Kit.wide(Kit.fit(Kit.small(feed, 23), 250.0)), Kit.wide(Kit.fit(Kit.small(family, 23), 280.0))], 10))
	var sum := int(k.fort.purse)
	var purse_button := Kit.button(Loc.t("qala.xazina", {"n": Loc.number(sum)}), "TugmaYashil", _do.bind(Fort.take_purse.bind(k), "tovush/tanga_2"), "", 70)
	purse_button.disabled = sum < 1
	var store := Kit.button(Loc.t("mulk.ombor", {"n": int(Fort.stored_all(k)), "max": int(spec.room)}), "TugmaNil", func() -> void: game.open(QalaStore.new(game)), "", 70)
	list.add_child(Kit.row([Kit.wide(Kit.fit(Kit.small(purse_button, 23), 250.0)), Kit.wide(Kit.fit(Kit.small(store, 23), 280.0))], 10))
	list.add_child(HSeparator.new())
	var next := Fort.step_price(k)
	if next > 0:
		var after: Dictionary = steps[k.fort.step]
		list.add_child(Kit.small(Kit.para(Loc.t("qala.keyingi", {"nom": after.name, "matn": after.text, "n": int(after.homes)}), "MatnQora"), 22))
		list.add_child(_step(Loc.t("mulk.qurish"), next, 0, k.money >= next, _do.bind(Fort.grow.bind(k), "tovush/eshik_ochish")))
	list.add_child(Kit.small(Kit.para(Fort.site(k).text, "IzohQora"), 20))
	return list


func _kasblar() -> Control:
	var idle := Fort.idle(k)
	var list := Kit.column([Kit.row([Kit.picture("odamlar", 44), Kit.wide(Kit.fit(Kit.label(Loc.t("qala.bosh", {"n": idle}), "NomQora"), 520.0))], 8)], 8)
	for job: String in k.world.qala.jobs:
		if Fort.open(k, job) or int(k.world.qala.jobs[job].step) == k.fort.step + 1:
			list.add_child(HSeparator.new())
			list.add_child(_job(job))
	return list


func _job(job: String) -> Control:
	var spec: Dictionary = k.world.qala.jobs[job]
	var open := Fort.open(k, job)
	var n := Fort.hands(k, job)
	var most := Fort.hands_most(k, job)
	var pocket := PanelContainer.new()
	pocket.add_theme_stylebox_override("panel", Kit.pocket())
	pocket.add_child(Kit.picture(spec.picture, 64))
	pocket.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var each := float(spec.get("food", spec.get("day", spec.get("sells", spec.get("guard", 0.0)))))
	if job == "dehqon":
		each *= float(Fort.site(k).food)
	elif job == "rastachi":
		each *= float(Fort.site(k).market)
	var words := Kit.column([
		Kit.row([Kit.fit(Kit.label(spec.name, "NomQora"), 170.0), Kit.space(), Pips.new(Fort.built(k, job), spec.price.size())], 6),
		Kit.small(Kit.para(Loc.fill(spec.text, {"n": _day(each * maxi(1, n))}), "IzohQora"), 19)], 0)
	var minus := Kit.button("−", "TugmaKul", _do.bind(Fort.put.bind(k, job, -1)), "", 66)
	var plus := Kit.button("+", "TugmaKul", _do.bind(Fort.put.bind(k, job, 1)), "", 66)
	for b: Button in [minus, plus]:
		b.custom_minimum_size.x = 66
	minus.disabled = n < 1
	plus.disabled = n >= most or Fort.idle(k) < 1
	var count := Kit.label("%d/%d" % [n, most], "NomQora", HORIZONTAL_ALIGNMENT_CENTER)
	count.custom_minimum_size.x = 62
	var line := Kit.row([pocket, Kit.wide(words), minus, count, plus], 6)
	var all := Kit.column([line], 4)
	var price := Fort.build_price(k, job)
	if not open:
		line.modulate.a = 0.55
		all.add_child(Kit.small(Kit.label(Loc.t("qala.qadam_kerak", {"nom": k.world.qala.steps[int(spec.step) - 1].name}), "IzohQora"), 20))
	elif price > 0:
		var build := Kit.small(Kit.button(Loc.t("qala.bino", {"nom": spec.nom, "n": Loc.number(price)}), "TugmaSariq", _do.bind(Fort.build.bind(k, job), "tovush/eshik_ochish"), "", 58), 22) as Button
		build.disabled = k.money < price
		all.add_child(build)
	return all

