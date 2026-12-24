class_name MulkScreen
extends Screen
## What is one's own in this town: the workshop, the inn, the arms of the men,
## and how far the next title is. On the left one sees the inn itself.

const TABS := ["ustaxona", "saroy", "aslaha", "martaba"]
const WIDE := 640.0

static var tab := 0 # the last one looked at

var _to := 0 # where the second caravan would go
var _stake := 0

var _built := false # the inn has just grown: look at it for a moment


func _init(owner_game: Game) -> void:
	super(owner_game)
	in_the_open = true


func _build() -> void:
	game.world.look_at_inn(k.city, Estate.inn_level(k, k.city))
	var tabs := Kit.row([], 6)
	for i in TABS.size():
		var b := Kit.button(Loc.t("mulk." + TABS[i]), "TugmaKul", func() -> void:
			tab = i
			refresh(), "", 60)
		Kit.fit(Kit.small(b, 24), 118.0)
		b.toggle_mode = true
		b.set_pressed_no_signal(i == tab)
		tabs.add_child(Kit.wide(b))
	var body: Control = call("_" + TABS[tab])
	var paper := Kit.panel("PanelOq", Kit.scroll(Kit.margins(body, 4, 0, 10, 0)))
	paper.custom_minimum_size.x = WIDE
	frame(Loc.t("mulk.nom", {"shahar": game.place_name(k.city)}), Kit.row([Kit.space(), Kit.column([tabs, Kit.tall(paper)], 6)], 0), purse(), true, true)


## A picture, a name, how far it has grown and a line about it.
func _head(picture: String, name: String, level: int, most: int, text: String) -> Control:
	var pocket := PanelContainer.new()
	pocket.add_theme_stylebox_override("panel", Kit.pocket())
	pocket.add_child(Kit.picture(picture, 104))
	pocket.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	var words := Kit.column([Kit.row([Kit.fit(Kit.label(name, "NomQora"), 300.0), Kit.space(), Pips.new(level, most)], 10), Kit.small(Kit.para(text, "IzohQora"), 21)], 2)
	return Kit.row([pocket, Kit.wide(words)], 14)


func _bar(text: String, now: float, most: float) -> Control:
	var bar := ProgressBar.new()
	bar.max_value = maxf(1.0, most)
	bar.value = now
	bar.show_percentage = false
	bar.custom_minimum_size.y = 38
	var l := Kit.small(Kit.label(text, "Nom", HORIZONTAL_ALIGNMENT_CENTER), 21)
	l.add_theme_constant_override("outline_size", 7)
	l.add_theme_color_override("font_outline_color", Kit.DARK)
	l.set_anchors_preset(Control.PRESET_FULL_RECT)
	bar.add_child(l)
	return bar


## The big button for the next step, or why it cannot be taken yet.
func _step(text: String, price: int, title: int, may: bool, press: Callable) -> Control:
	var b := Kit.button("%s  %s" % [text, Loc.number(price)], "TugmaSariq", press, "tanga_qora", 74)
	b.disabled = not may
	if may:
		return b
	var why := Loc.t("mulk.martaba_kerak", {"nom": k.world.mulk.titles[title].name}) if k.title < title else Loc.t("bozor.pul_yoq")
	return Kit.column([b, Kit.small(Kit.label(why, "IzohQora", HORIZONTAL_ALIGNMENT_CENTER), 20)], 0)


# --- the workshop -----------------------------------------------------------

func _ustaxona() -> Control:
	var spec: Dictionary = k.world.mulk.shops[k.city]
	var level := Estate.shop_level(k, k.city)
	var good: String = k.world.goods[spec.gives].name.to_lower()
	var list := Kit.column([_head(spec.gives, spec.name, level, spec.price.size(), spec.text)], 12)
	if level > 0:
		var shop: Dictionary = k.shops[k.city]
		var ready := int(shop.stock)
		list.add_child(_bar(Loc.t("mulk.tayyor", {"n": ready, "max": Estate.shop_room(k, k.city), "mol": good}), shop.stock, Estate.shop_room(k, k.city)))
		if spec.has("raw"):
			var raw: String = spec.raw
			var give := Kit.small(Kit.button(Loc.t("mulk.xom_ber", {"mol": k.world.goods[raw].name.to_lower()}), "TugmaKul", _do.bind(Estate.supply.bind(k, 9999)), "", 58), 23) as Button
			give.disabled = k.cargo[raw] == 0 or int(shop.raw) >= int(k.world.mulk.raw_most) * level
			list.add_child(Kit.row([Kit.wide(_bar(Loc.t("mulk.xom", {"n": int(shop.raw), "max": int(k.world.mulk.raw_most) * level, "mol": k.world.goods[raw].name.to_lower()}), shop.raw, k.world.mulk.raw_most * level), 1.3), Kit.wide(give)], 10))
		var room := int((k.capacity() - k.load_weight()) / k.world.goods[spec.gives].weight)
		var n := mini(mini(ready, room), int(k.money / spec.coin))
		var take := Kit.button(Loc.t("mulk.ol", {"n": n, "haq": Loc.number(n * int(spec.coin))}), "TugmaYashil", _do.bind(Estate.fetch.bind(k, 9999)), "", 74)
		take.disabled = n < 1
		list.add_child(take)
		if n < 1:
			list.add_child(Kit.small(Kit.label(Loc.t("mulk.hali_yoq") if ready < 1 else (Loc.t("bozor.joy_yoq") if room < 1 else Loc.t("bozor.pul_yoq")), "IzohQora", HORIZONTAL_ALIGNMENT_CENTER), 20))
	var next := Estate.shop_price(k, k.city)
	list.add_child(HSeparator.new())
	list.add_child(Kit.para(Loc.t("mulk.kuniga", {"a": _day(Estate.per_day(k, k.city)), "b": _day(spec.day[level]), "mol": good, "haq": int(spec.coin)}) if next > 0 else Loc.t("mulk.usta_boshqa", {"a": _day(Estate.per_day(k, k.city)), "mol": good}), "MatnQora"))
	if next > 0:
		list.add_child(_step(Loc.t("mulk.ochish" if level == 0 else "mulk.kengaytirish"), next, int(k.world.mulk.shop_title), Estate.may_build_shop(k), _do.bind(Estate.build_shop.bind(k), "tovush/eshik_ochish")))
	list.add_child(_elsewhere())
	return list


static func _day(n: float) -> String:
	return str(snappedf(n, 0.1)).trim_suffix(".0")


## What waits in the other towns.
func _elsewhere() -> Control:
	var words := []
	for city: String in k.shops:
		if city != k.city:
			words.append("%s: %d %s" % [game.place_name(city), int(k.shops[city].stock), k.world.goods[k.world.mulk.shops[city].gives].name.to_lower()])
	return Kit.small(Kit.para(Loc.t("mulk.boshqa", {"nima": ", ".join(words)}), "IzohQora"), 20) if not words.is_empty() else Kit.space()


# --- the inn ----------------------------------------------------------------

func _saroy() -> Control:
	var spec: Dictionary = k.world.mulk.inns
	var level := Estate.inn_level(k, k.city)
	var list := Kit.column([_head("saroy", Loc.t("mulk.saroying") if level > 0 else Loc.t("mulk.bosh_yer"), level, spec.levels.size(),
			Loc.t("mulk.saroy_bor", {"n": int(spec.guests[level - 1])}) if level > 0 else Loc.t("mulk.saroy_yoq"))], 12)
	if level > 0:
		var sum := int(k.inns.get(k.city, {}).get("purse", 0))
		var purse_button := Kit.button(Loc.t("mulk.mehmon", {"n": Loc.number(sum)}), "TugmaYashil", _do.bind(Estate.take_purse.bind(k), "tovush/tanga_2"), "", 70)
		purse_button.disabled = sum < 1
		var store := Kit.button(Loc.t("mulk.ombor", {"n": Estate.stored_weight(k, k.city), "max": Estate.store_room(k, k.city)}), "TugmaNil", func() -> void: game.open(StoreScreen.new(game)), "", 70)
		list.add_child(Kit.row([Kit.wide(Kit.fit(purse_button, 240.0)), Kit.wide(Kit.fit(store, 240.0))], 10))
	list.add_child(HSeparator.new())
	for i in spec.levels.size():
		var line := Kit.row([Kit.icon("tayyor_qora" if i < level else "saroy_qora", 34), Kit.wide(Kit.small(Kit.para("%d. %s. %s" % [i + 1, spec.levels[i], spec.text[i]], "MatnQora"), 22))], 10)
		line.modulate.a = 1.0 if i <= level else 0.55
		list.add_child(line)
	var next := Estate.inn_price(k, k.city)
	if next > 0:
		list.add_child(_step(Loc.t("mulk.qurish" if level == 0 else "mulk.kengaytirish"), next, int(k.world.mulk.inn_title), Estate.may_build_inn(k), _do.bind(Estate.build_inn.bind(k), "tovush/eshik_ochish")))
	elif level == 0:
		list.add_child(Kit.para(Loc.t("mulk.ota_saroyi"), "MatnQora"))
	if level > 0 and k.title >= int(k.world.mulk.second.title) - 1:
		list.add_child(HSeparator.new())
		list.add_child(_second())
	return list


# --- the second caravan -----------------------------------------------------

func _second() -> Control:
	var spec: Dictionary = k.world.mulk.second
	var s := k.second
	var list := Kit.column([Kit.label(Loc.t("mulk.ikkinchi"), "NomQora")], 8)
	if Second.on(k):
		var slots := {"kim": spec.leaders[s.who].name, "a": game.place_name(s.a), "b": game.place_name(s.b), "n": Loc.number(s.stake), "kun": maxi(0, int(s.until) - k.day), "marta": int(s.rounds)}
		list.add_child(Kit.small(Kit.para(Loc.t("mulk.ikkinchi_yolda", slots), "MatnQora"), 22))
		if Second.here(k):
			var take := Kit.button(Loc.t("mulk.ikkinchi_foyda", {"n": Loc.number(s.purse)}), "TugmaYashil", _do.bind(Second.take.bind(k), "tovush/tanga_2"), "", 70)
			take.disabled = int(s.purse) < 1
			list.add_child(Kit.row([Kit.wide(Kit.fit(take, 300.0), 1.5), Kit.wide(Kit.fit(Kit.button(Loc.t("mulk.ikkinchi_qaytar"), "TugmaKul", _do.bind(Second.stop.bind(k)), "", 70), 200.0))], 10))
		return list
	var there := Second.ends(k)
	if k.title < int(spec.title) or there.is_empty():
		list.add_child(Kit.small(Kit.para(Loc.t("mulk.ikkinchi_shart", {"nom": k.world.mulk.titles[int(spec.title)].name}), "MatnQora"), 22))
		return list
	var to: String = there[_to % there.size()]
	var stake: int = int(spec.stakes[_stake])
	list.add_child(Kit.small(Kit.para(Loc.t("mulk.ikkinchi_izoh"), "MatnQora"), 22))
	list.add_child(Kit.row([
		Kit.wide(Kit.fit(Kit.button(Loc.t("mulk.ikkinchi_shahar", {"shahar": game.place_name(to), "kun": Second.days(k, k.city, to)}), "TugmaKul", func() -> void:
			_to += 1
			refresh(), "", 66), 270.0)),
		Kit.wide(Kit.fit(Kit.button(Loc.t("mulk.ikkinchi_pul", {"n": Loc.number(stake)}), "TugmaKul", func() -> void:
			_stake = (_stake + 1) % spec.stakes.size()
			refresh(), "", 66), 270.0))], 10))
	for who: String in spec.leaders:
		var leader: Dictionary = spec.leaders[who]
		var go := Kit.small(Kit.button(Loc.t("mulk.ikkinchi_yubor"), "TugmaSariq", _do.bind(Second.start.bind(k, who, to, stake), "tovush/qongiroq_kichik_1"), "", 66), 22) as Button
		go.disabled = not Second.may_start(k, to, stake)
		go.custom_minimum_size.x = 150
		go.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		list.add_child(Kit.row([Kit.wide(Kit.column([Kit.fit(Kit.label(leader.name, "NomQora"), 330.0), Kit.small(Kit.para(Loc.t("mulk.ikkinchi_haq", {"matn": leader.text, "a": roundi(leader.gain * 100.0), "b": roundi(leader.risk * 100.0)}), "IzohQora"), 20)], 0)), go], 10))
	return list


# --- arms -------------------------------------------------------------------

func _aslaha() -> Control:
	var list := Kit.column([Kit.small(Kit.para(Loc.t("mulk.aslaha_izoh", {"p": roundi((Estate.power(k) - 1.0) * 100.0)}), "MatnQora"), 23)], 12)
	for kind: String in k.world.mulk.arms:
		var spec: Dictionary = k.world.mulk.arms[kind]
		var level := int(k.arms.get(kind, 0))
		list.add_child(_head(kind, spec.name, level, spec.price.size(), Loc.t("mulk.%s_izoh" % kind)))
		if Estate.arms_price(k, kind) > 0:
			list.add_child(_step(Loc.t("mulk.olish"), Estate.arms_price(k, kind), int(k.world.mulk.arms_title[level]), Estate.may_arm(k, kind), _do.bind(Estate.arm.bind(k, kind), "tovush/qilich_sugurish")))
	return list


# --- standing ---------------------------------------------------------------

func _martaba() -> Control:
	var titles: Array = k.world.mulk.titles
	var list := Kit.column([_head("karvonboshi", Estate.title_name(k), k.title, titles.size() - 1, titles[k.title].opens)], 10)
	var wants := Estate.wants(k)
	if not wants.is_empty():
		list.add_child(Kit.label(Loc.t("mulk.keyingi", {"nom": titles[k.title + 1].name}), "NomQora"))
		for w: Dictionary in wants:
			list.add_child(_bar(Loc.t("mulk.shart_" + w.what, {"a": Loc.number(mini(w.have, w.need)), "b": Loc.number(w.need)}), minf(w.have, w.need), w.need))
	list.add_child(HSeparator.new())
	for i in range(1, titles.size()):
		var line := Kit.row([Kit.icon("tayyor_qora" if i <= k.title else "tamga_qora", 34), Kit.wide(Kit.small(Kit.para("%s. %s" % [titles[i].name, titles[i].opens], "MatnQora"), 22))], 10)
		line.modulate.a = 1.0 if i <= k.title + 1 else 0.55
		list.add_child(line)
	return list


func _do(action: Callable, sound := "tovush/qop_1") -> void:
	if action.call():
		Sound.play(sound)
	game.tale.promote()
	refresh()


func close() -> void:
	game.world.unlook()
	super()


## Three small lozenges, as many filled as steps are taken.
class Pips:
	extends Control
	var have := 0
	var most := 0

	func _init(level: int, all: int) -> void:
		have = level
		most = all
		custom_minimum_size = Vector2(all * 30, 34)
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		for i in most:
			var c := Vector2(15 + i * 30, 19)
			var shape := PackedVector2Array([c + Vector2(0, -12), c + Vector2(12, 0), c + Vector2(0, 12), c + Vector2(-12, 0)])
			draw_colored_polygon(shape, Kit.RED if i < have else Color(Kit.DARK, 0.18))
			shape.append(shape[0])
			draw_polyline(shape, Color(Kit.DARK, 0.6), 2.0, true)
