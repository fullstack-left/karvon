class_name JournalScreen
extends Screen
## The journal: what to do next, what every trip has brought, how four kinds of people think of the caravan
## and what its leader has learnt.

const TABS := ["ishlar", "daftar", "obro", "konikma"]
const GROUPS := {"savdogar": "tarozi", "kochmanchi": "tuya", "hokim": "tamga", "qaroqchi": "xavf"}

var tab := "ishlar"


func _init(owner_game: Game) -> void:
	super(owner_game)
	if k.points() > 0:
		tab = "konikma"


func _build() -> void:
	var tabs := Kit.row([], 6)
	for t: String in TABS:
		var b := Kit.button(Loc.t("kundalik." + t) + (" (%d)" % k.points() if t == "konikma" and k.points() > 0 else ""), "TugmaKul", func() -> void:
			tab = t
			refresh(), "", 62)
		b.toggle_mode = true
		b.set_pressed_no_signal(t == tab)
		tabs.add_child(Kit.wide(b))
	var body: Control = {"ishlar": _tasks, "daftar": _book, "obro": _standing, "konikma": _skills}[tab].call()
	frame(Loc.t("shahar.kundalik"), Kit.column([tabs, Kit.tall(Kit.panel("PanelOq", body))], 8), [Kit.label(Loc.t("kun", {"n": k.day}))])


func _tasks() -> Control:
	var now := Kit.column([Kit.label(Loc.t("kundalik.keyingi"), "NomQora"), Kit.para(Story.journal(k), "MatnQora")], 6)
	for id: String in k.quests:
		if k.quests[id].done:
			continue
		var q: Dictionary = k.world.story.quests[id]
		var text: String = q.journal
		if q.get("wait", {}).has("sold"):
			text += " " + Loc.t("kundalik.sotildi", {"n": k.quests[id].have, "jami": int(q.wait.sold.units)})
		if k.quests[id].until > 0:
			text += " " + Loc.t("gacha", {"kun": k.quests[id].until})
		now.add_child(Kit.row([Kit.icon("buyurtma_qora", 40), Kit.para("%s. %s" % [q.title, text], "IzohQora")], 12))
	if k.clues.size() > 0:
		now.add_child(Kit.label(Loc.t("kundalik.izlar", {"n": k.clues.size()}), "MatnQora"))
	var found: int = k.places.size()
	var open: int = k.world.map.places.values().filter(func(p: Dictionary) -> bool: return int(p.region) <= int(k.flags.region)).size()
	now.add_child(Kit.label(Loc.t("kundalik.joylar", {"n": found, "jami": open}), "MatnQora"))
	var old := Kit.column([Kit.label(Loc.t("kundalik.bitgan"), "NomQora")], 4)
	var ids: Array = k.quests.keys().filter(func(id: String) -> bool: return k.quests[id].done)
	ids.reverse()
	for id: String in ids:
		old.add_child(Kit.row([Kit.icon("tayyor_qora", 34), Kit.para("%s. %s" % [k.world.story.quests[id].title, k.world.story.quests[id].ends[k.quests[id].end].text], "IzohQora")], 10))
	return Kit.row([Kit.scroll(now), Kit.scroll(old)], 26)


## The book of the house: a line that climbs, and the trips one by one.
func _book() -> Control:
	var points: Array = k.ledger.map(func(l: Dictionary) -> Array: return [l.day, l.worth])
	points.append([k.day, Ledger.worth(k)])
	var left := Kit.column([Kit.label(Loc.t("daftar.boylik"), "NomQora"), Kit.tall(Worth.new(points)), Kit.para(Loc.t("daftar.izoh"), "IzohQora")], 8)
	var list := Kit.column([], 4)
	for t: Dictionary in Ledger.trips(k):
		var gain := Kit.small(Kit.label(Loc.signed(t.gain), "NomQora", HORIZONTAL_ALIGNMENT_RIGHT), 26)
		gain.add_theme_color_override("font_color", Trend.color(signf(t.gain)))
		var arrow := Control.new()
		arrow.custom_minimum_size = Vector2(20, 26)
		arrow.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		arrow.draw.connect(func() -> void: Trend.draw_arrow(arrow, Rect2(Vector2.ZERO, arrow.size), signf(t.gain)))
		list.add_child(Kit.row([Kit.wide(Kit.small(Kit.label("%s → %s" % [game.place_name(t.from), game.place_name(t.to)], "MatnQora"), 22)),
			Kit.small(Kit.label(Loc.t("daftar.kun", {"n": t.days}), "IzohQora"), 20), arrow, gain], 10))
	if list.get_child_count() == 0:
		list.add_child(Kit.para(Loc.t("daftar.bosh"), "IzohQora"))
	return Kit.row([Kit.wide(left, 1.15), Kit.wide(Kit.column([Kit.label(Loc.t("daftar.safarlar"), "NomQora"), Kit.scroll(list)], 8))], 26)


func _standing() -> Control:
	var list := Kit.column([], 14, BoxContainer.ALIGNMENT_CENTER)
	for group: String in GROUPS:
		var bar := Meter.new(k.rep[group])
		bar.custom_minimum_size = Vector2(320, 40)
		var rank := k.rank(group)
		var key := "obro.%s.%d" % [group, clampi(rank, -2, 3)]
		list.add_child(Kit.row([Kit.icon(GROUPS[group] + "_qora", 62), Kit.wide(Kit.label(Loc.t("guruh." + group), "NomQora"), 0.8), bar,
			Kit.wide(Kit.para(Loc.t(key), "IzohQora"), 1.3)], 20))
	return list


func _skills() -> Control:
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 12)
	grid.add_theme_constant_override("v_separation", 10)
	for id: String in k.world.skills:
		var s: Dictionary = k.world.skills[id]
		var dots := Kit.row([], 6)
		for i in int(s.levels):
			var knot := Kit.icon("shox_oq", 40)
			knot.modulate = Kit.YELLOW if i < k.skills[id] else Color(1, 1, 1, 0.25)
			dots.add_child(knot)
		var learn := Kit.button(Loc.t("kundalik.organ"), "TugmaSariq", func() -> void:
			k.learn(id)
			refresh(), "", 58)
		learn.add_theme_font_size_override("font_size", 25)
		learn.disabled = k.points() < 1 or k.skills[id] >= int(s.levels)
		grid.add_child(Kit.tall(Kit.wide(Kit.panel("PanelNil", Kit.column([
			Kit.row([Kit.wide(Kit.label(s.name, "Nom")), dots], 10), Kit.tall(Kit.para(Loc.t("konikma." + id), "Izoh")), learn], 4)))))
	var next := ""
	for goal: float in k.world.xp:
		if k.xp < goal:
			next = Loc.t("kundalik.tajriba", {"n": Loc.number(k.xp), "keyin": Loc.number(int(goal))})
			break
	return Kit.column([Kit.label(next if next != "" else Loc.t("kundalik.usta"), "MatnQora"), Kit.tall(grid)], 8)


## A stitched line from -3 to 3.
class Meter extends Control:
	var value := 0.0

	func _init(v: float) -> void:
		value = v

	func _draw() -> void:
		var y := size.y / 2.0
		var middle := size.x / 2.0
		draw_line(Vector2(0, y), Vector2(size.x, y), Color(Kit.DARK, 0.25), 10)
		var end := middle + value / 3.0 * middle
		draw_line(Vector2(middle, y), Vector2(end, y), Kit.GREEN if value >= 0 else Kit.RED, 14)
		for i in 7:
			var x := size.x * i / 6.0
			draw_line(Vector2(x, y - 9), Vector2(x, y + 9), Kit.DARK, 3)
		draw_circle(Vector2(end, y), 12, Kit.DARK)
