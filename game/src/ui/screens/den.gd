class_name DenScreen
extends MulkScreen
## Suho's den: the men and what they think of him, whom the spies have seen,
## and the pile to be shared. Out on the ride the same window only tells.

const PAGES := ["uya", "moljal", "olja"]

static var page := 1

var away := false
var _life: Scenery


func _init(owner_game: Game, far_from_home := false) -> void:
	super(owner_game)
	away = far_from_home


func _build() -> void:
	if not away:
		_show_den()
	var tabs := Kit.row([], 6)
	for i in PAGES.size():
		var b := Kit.button(Loc.t("suho.bet_" + PAGES[i]), "TugmaKul", func() -> void:
			page = i
			refresh(), "", 60)
		Kit.fit(Kit.small(b, 24), 190.0)
		b.toggle_mode = true
		b.set_pressed_no_signal(i == page)
		tabs.add_child(Kit.wide(b))
	var paper := Kit.panel("PanelOq", Kit.scroll(Kit.margins(call("_" + PAGES[page]), 4, 0, 10, 0)))
	paper.custom_minimum_size.x = WIDE
	frame(Loc.t("suho.uya") if not away else Loc.t("suho.toda"), Kit.row([Kit.space(), Kit.column([tabs, Kit.tall(paper)], 6)], 0), purse(), true, not away)


## From before the fire, with the tents behind it.
func _show_den() -> void:
	var world := game.world
	var m: Vector2 = k.world.map.places[Outlaw.home(k)].pos
	var way := deg_to_rad(float(Plan.all().places[Outlaw.home(k)].way)) + PI / 2.0
	world.gaze = m
	world.terrain.follow(m)
	world.places.follow(m, true)
	if _life == null or _life.name != "Uya%d" % k.outlaw.den:
		if _life:
			_life.free()
		_life = Scenery.new(world, m, way)
		_life.name = "Uya%d" % k.outlaw.den
		world.add_child(_life)
		_life.fill(Scenery.book()["suho_%d" % k.outlaw.den])
	var from := world.ground.spot(_life.at(-10.0, 1.0)) + Vector3.UP * 4.6
	var to := world.ground.spot(_life.at(6.0, 0.0)) + Vector3.UP * 1.2 - from
	world.look(from, Vector2(atan2(to.y, Vector2(to.x, to.z).length()), atan2(-to.x, -to.z) - 0.27), 58.0)


func _process(delta: float) -> void:
	if _life:
		_life.step(delta, game.world.rig.camera.position)


func _exit_tree() -> void:
	if _life and is_instance_valid(_life):
		_life.queue_free()


func _uya() -> Control:
	var o := k.outlaw
	var dens: Array = Outlaw.book(k).dens
	var spec := Outlaw.den(k)
	var list := Kit.column([_head("odamlar", spec.name, o.den, dens.size(), spec.text)], 10)
	list.add_child(_bar(Loc.t("suho.odam", {"n": k.guards, "max": Outlaw.men_most(k)}), k.guards, Outlaw.men_most(k)))
	list.add_child(_bar(Loc.t("suho.sadoqat", {"n": roundi(o.loyalty)}), o.loyalty, 100.0))
	list.add_child(_bar(Loc.t("suho.dahshat", {"n": roundi(o.fear)}), o.fear, 100.0))
	list.add_child(_bar(Loc.t("suho.quvgin", {"n": roundi(o.hunt)}), o.hunt, 100.0))
	if away:
		list.add_child(Kit.small(Kit.para(Story.journal(k), "MatnQora"), 23))
		return list
	var man := Kit.button(Loc.t("suho.yolla", {"n": int(Outlaw.book(k).man)}), "TugmaNil", _do.bind(Outlaw.hire.bind(k), "tovush/qongiroq_kichik_1"), "", 66)
	man.disabled = not Outlaw.may_hire(k)
	var pack := Kit.button(Loc.t("suho.yuk_oti", {"a": k.camels, "n": int(Outlaw.book(k).pack)}), "TugmaKul", _do.bind(Outlaw.buy_pack.bind(k), "tovush/tuya_ovoz_1"), "", 66)
	pack.disabled = not Outlaw.may_buy_pack(k)
	list.add_child(Kit.row([Kit.wide(Kit.fit(Kit.small(man, 23), 270.0)), Kit.wide(Kit.fit(Kit.small(pack, 23), 270.0))], 10))
	var next := Outlaw.den_price(k)
	if next > 0:
		var after: Dictionary = dens[o.den]
		list.add_child(HSeparator.new())
		list.add_child(Kit.small(Kit.para(Loc.t("suho.keyingi_uya", {"nom": after.name, "matn": after.text, "n": int(after.men)}), "MatnQora"), 22))
		list.add_child(_step(Loc.t("mulk.qurish"), next, 0, k.money >= next, _do.bind(Outlaw.dig_in.bind(k), "tovush/eshik_ochish")))
	list.add_child(HSeparator.new())
	for kind: String in k.world.mulk.arms:
		var arm: Dictionary = k.world.mulk.arms[kind]
		var level := int(k.arms.get(kind, 0))
		if level < mini(arm.price.size(), o.den):
			var price := int(arm.price[level])
			var b := Kit.button(Loc.t("qala.bino", {"nom": arm.name, "n": Loc.number(price)}), "TugmaKul", _do.bind(_arm.bind(kind, price), "tovush/qilich_sugurish"), kind, 60)
			b.disabled = k.money < price
			list.add_child(Kit.small(b, 22))
	return list


func _arm(kind: String, price: int) -> bool:
	if k.money < price:
		return false
	k.money -= price
	k.arms[kind] = int(k.arms.get(kind, 0)) + 1
	return true


func _moljal() -> Control:
	var list := Kit.column([Kit.small(Kit.para(Loc.t("suho.ayg'oqchi" if not away else "suho.nishon_yoq"), "MatnQora"), 23)], 10)
	var tips: Array = k.jobs.filter(func(j: Dictionary) -> bool: return j.kind == "talon")
	if away and tips.is_empty():
		return list
	if away:
		list.get_child(0).queue_free()
	else:
		tips += k.outlaw.tips
	for job: Dictionary in tips:
		list.add_child(HSeparator.new())
		list.add_child(_tip(job))
	return list


func _tip(job: Dictionary) -> Control:
	var good: String = job.goods.keys()[0]
	var pocket := PanelContainer.new()
	pocket.add_theme_stylebox_override("panel", Kit.pocket())
	pocket.add_child(Kit.picture(good, 76))
	pocket.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	var far: float = game.world.rider.place.distance_to(job.spots[0])
	var words := Kit.column([
		Kit.row([Kit.fit(Kit.label(Loc.t("suho." + job.party), "NomQora"), 330.0), Kit.space(), Kit.label(Loc.number(job.value), "NomQora")], 6),
		Kit.small(Kit.para(Loc.t("suho.mol", {"n": job.goods[good], "mol": k.world.goods[good].name.to_lower(), "k": job.guards, "m": roundi(far / 50.0) * 50, "kun": maxi(0, int(job.until) - k.day)}), "IzohQora"), 20)], 0)
	var all := Kit.column([Kit.row([pocket, Kit.wide(words)], 12)], 6)
	if job in k.jobs:
		all.add_child(Kit.small(Kit.label(Loc.t("suho.tanlangan"), "NomQora"), 22))
	else:
		all.add_child(Kit.small(Kit.button(Loc.t("suho.shuni"), "TugmaSariq", _do.bind(_choose.bind(job), "tovush/qongiroq_kichik_1"), "xavf_qora", 64), 23))
	return all


func _choose(job: Dictionary) -> bool:
	Outlaw.choose(k, job)
	return true


func _olja() -> Control:
	var sum := Outlaw.pile(k)
	var list := Kit.column([Kit.small(Kit.para(Loc.t("suho.xaridor"), "MatnQora"), 23)], 10)
	for good: String in k.cargo:
		if k.cargo[good] > 0:
			list.add_child(Kit.row([Kit.picture(good, 52), Kit.wide(Kit.label(k.world.goods[good].name, "NomQora")), Kit.label(str(k.cargo[good]), "NomQora")], 10))
	list.add_child(HSeparator.new())
	list.add_child(Kit.label(Loc.t("suho.uyum", {"n": Loc.number(sum)}), "NomQora"))
	for i in 3:
		var share: Array = Outlaw.book(k).shares[i]
		var b := Kit.button(Loc.t("suho.bolish_%d" % i, {"n": Loc.number(roundi(sum * (1.0 - float(share[0])))), "s": Loc.signed(int(share[1]))}), ["TugmaKul", "TugmaNil", "TugmaYashil"][i], _do.bind(Outlaw.divide.bind(k, i), "tovush/tanga_2"), "", 66)
		b.disabled = away or sum < 1
		list.add_child(Kit.small(b, 22))
	if away:
		list.add_child(Kit.small(Kit.para(Loc.t("suho.uyada_bolinadi"), "IzohQora"), 20))
	return list
