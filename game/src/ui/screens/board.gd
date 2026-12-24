class_name BoardScreen
extends Screen
## The board by the gate: what is asked for in this town, and beside it what
## one has taken on, with the days that are left.


func _build() -> void:
	var left := Kit.column([], 10)
	for job: Dictionary in Board.offers(k):
		left.add_child(_offer(job))
	if Board.offers(k).is_empty():
		left.add_child(Kit.para(Loc.t("taxta.bosh"), "MatnQora"))
	var right := Kit.column([Kit.fit(Kit.label(Loc.t("taxta.olingan", {"n": k.jobs.size(), "max": int(Board.book(k).most)}), "NomQora"), 270.0)], 10)
	for job: Dictionary in k.jobs:
		right.add_child(_taken(job))
	if k.jobs.is_empty():
		right.add_child(Kit.para(Loc.t("taxta.yoq"), "IzohQora"))
	var one := Kit.wide(Kit.panel("PanelOq", Kit.scroll(Kit.margins(left, 4, 2, 10, 2))), 1.55)
	var two := Kit.wide(Kit.panel("PanelOq", Kit.scroll(Kit.margins(right, 4, 2, 10, 2))))
	frame(Loc.t("taxta.nom", {"shahar": game.place_name(k.city)}), Kit.row([one, two], 14), purse())


func _picture(job: Dictionary, size: float) -> Control:
	var pocket := PanelContainer.new()
	pocket.add_theme_stylebox_override("panel", Kit.pocket())
	pocket.add_child(Kit.picture(job.get("good", Board.spec(k, job).picture), size))
	pocket.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	return pocket


func _offer(job: Dictionary) -> Control:
	var spec := Board.spec(k, job)
	var slots := Board.slots(k, job)
	var words := Kit.column([
		Kit.row([Kit.fit(Kit.label(spec.name, "NomQora"), 196.0), Kit.space(), Kit.tag("kun_qora", Loc.t("taxta.kun", {"n": int(job.days)}), "IzohQora"), Kit.tag("tanga_qora", Loc.number(job.pay), "NomQora")], 14),
		Kit.small(Kit.para(Loc.fill(Board.text(k, job), slots), "IzohQora"), 21)], 2)
	var cost := int(job.get("cost", 0))
	var b := Kit.small(Kit.button(Loc.t("taxta.olish") if cost == 0 else Loc.t("taxta.sotib", {"n": Loc.number(cost)}), "", func() -> void:
		Board.take(k, job)
		Sound.play("interfeys/ui_qogoz")
		refresh(), "", 72), 23) as Button
	b.disabled = not Board.may_take(k, job)
	b.custom_minimum_size.x = 140
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	return Kit.column([Kit.row([_picture(job, 84), Kit.wide(words), b], 12), HSeparator.new()], 8)


func _taken(job: Dictionary) -> Control:
	var spec := Board.spec(k, job)
	var left := int(job.until) - k.day
	var state := Loc.t("taxta.tayyor") if job.done else Loc.fill(spec.todo, Board.slots(k, job))
	var words := Kit.column([Kit.fit(Kit.label(spec.name, "NomQora"), 190.0), Kit.small(Kit.para(state, "IzohQora"), 21)], 0)
	var row := Kit.row([Kit.tag("kun_qora", Loc.t("taxta.qoldi", {"n": left}), "IzohQora"), Kit.space()], 8)
	if job.kind == "buyurtma" and k.city == job.to and not job.done:
		var n := mini(int(job.units), k.cargo[job.good])
		var give := Kit.small(Kit.button(Loc.t("taxta.topshir", {"n": n}), "TugmaSariq", _deliver.bind(job), "", 72), 21) as Button
		give.disabled = n < 1
		row.add_child(give)
	else:
		row.add_child(Kit.small(Kit.button(Loc.t("taxta.voz"), "TugmaKul", _give_up.bind(job), "", 72), 18))
	return Kit.column([Kit.row([_picture(job, 62), Kit.wide(words)], 10), row, HSeparator.new()], 6)


func _deliver(job: Dictionary) -> void:
	Board.deliver(k, job)
	Sound.any("tovush/tanga", 4)
	if job.done:
		var before := Tally.take(k)
		Board.settle(k)
		game.later(func() -> void:
			await game.errands.report(before)
			game.save())
	refresh()


func _give_up(job: Dictionary) -> void:
	game.later(func() -> void:
		var i := await game.ask(Board.spec(k, job).name, [{"who": "", "text": Loc.t("taxta.voz_savol")}], [
			{"text": Loc.t("taxta.voz"), "kind": "TugmaKul"}, {"text": Loc.t("taxta.qolsin"), "kind": ""}])
		if i == 0:
			Board.give_up(k, job)
		refresh())
