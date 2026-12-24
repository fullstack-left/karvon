class_name MarketScreen
extends Screen
## The bazaar as a trader sees it. Above, what the caravan carries; below, what
## the town sells; the same good stands in the same column. Between them two
## arrows: the green one brings goods up to the caravan, the red one takes them
## down to the bazaar. A tap on a good itself opens the deal with its prices.

const STEPS := [1, 5, 10, 0] # units for one tap on an arrow, 0 is all

static var step := 0 # which of them, kept from town to town

var _said := "" # what the last tap did, or why it did nothing
var _fine := true
var _columns := {} # good -> its arrows, to let the picture fly between them


func _build() -> void:
	var mine := Kit.row([Kit.label(Loc.t("bozor.karvonim"), "Nom")], 12)
	var words := _shelf_words()
	var want := Nudge.want(k) if not self is StoreScreen else ""
	var more: bool = step == 0 and (want == "ol" and Nudge.lacks(k) > 5 or want == "sot" and k.cargo[Nudge.good(k)] > 5) # first a bigger handful
	var word := Kit.small(Kit.label(_said if _said != "" else words[2], "Nom" if _said != "" else "Izoh", HORIZONTAL_ALIGNMENT_CENTER), 23) as Label
	if _said != "":
		word.add_theme_color_override("font_color", Kit.YELLOW if _fine else Trend.color(-1.0, true))
	mine.add_child(Kit.wide(word))
	for i in STEPS.size():
		var b := Kit.small(Kit.button(Loc.t("bozor.hammasi") if STEPS[i] == 0 else Loc.t("bozor.dona", {"n": STEPS[i]}), "TugmaKul", func() -> void:
			step = i
			refresh(), "", 50), 21) as Button
		b.custom_minimum_size.x = 72
		b.toggle_mode = true
		b.set_pressed_no_signal(step == i)
		mine.add_child(Nudge.light(b, more and i == 1))
	var middle := Kit.row([], 6)
	_columns.clear()
	for good: String in k.open_goods():
		var pair := _arrows(good)
		if want != "" and not more and good == Nudge.good(k) and want != "yol":
			Nudge.light(pair.get_child(1 if want == "ol" else 0))
		_columns[good] = pair
		middle.add_child(Kit.wide(pair))
	var theirs := Kit.row([Kit.label(words[0], "Nom"),
			Kit.wide(Kit.small(Kit.label(words[1], "Izoh", HORIZONTAL_ALIGNMENT_RIGHT), 21))], 12)
	var all := Kit.column([_shelf("PanelBinafsha", mine, _mine), Kit.margins(middle, 18, 0, 18, 0), _shelf("PanelNil", theirs, _theirs)], 0)
	frame(words[3], all, purse(), true, false, want == "yol")


## Name of the lower shelf, a line about it, about the arrows, and the title.
func _shelf_words() -> Array:
	var here := {"shahar": game.place_name(k.city)}
	return [Loc.t("bozor.shaharda", here), Loc.t("bozor.shaharda_izoh"), Loc.t("bozor.strelka_izoh"), Loc.t("bozor.nom", here)]


func _shelf(kind: String, head: Control, cell: Callable) -> Control:
	var row := Kit.row([], 6)
	for good: String in k.open_goods():
		row.add_child(Kit.wide(cell.call(good)))
	return Kit.tall(Kit.panel(kind, Kit.column([head, Kit.tall(row)], 4)))


## Down to the bazaar and up to the caravan.
func _arrows(good: String) -> HBoxContainer:
	var pair := Kit.row([], 4, BoxContainer.ALIGNMENT_CENTER)
	for up: bool in [false, true]:
		var b := Button.new()
		b.custom_minimum_size = Vector2(40, 62)
		b.focus_mode = Control.FOCUS_NONE
		var can := _can(good, up) == ""
		for state: String in ["normal", "hover", "pressed", "hover_pressed"]:
			var s := StyleBoxFlat.new()
			s.bg_color = (Trend.UP if up else Trend.DOWN) if can else Color("#4A3A54")
			if state == "pressed":
				s.bg_color = s.bg_color.darkened(0.25)
			s.border_color = Color(Kit.LIGHT, 0.85 if can else 0.25)
			s.set_border_width_all(3)
			s.set_corner_radius_all(14)
			b.add_theme_stylebox_override(state, s)
		b.draw.connect(func() -> void:
			var c := b.size / 2.0
			var way := -1.0 if up else 1.0
			var ink := Color(Color.WHITE, 1.0 if can else 0.35)
			b.draw_colored_polygon(PackedVector2Array([c + Vector2(0, way * 19), c + Vector2(-17, way * 1), c + Vector2(17, way * 1)]), ink)
			b.draw_rect(Rect2(c.x - 6.0, c.y - 17.0 if not up else c.y - 1.0, 12.0, 18.0), ink))
		b.pressed.connect(_move.bind(good, up))
		pair.add_child(Kit.wide(b))
	return pair


## How many the caravan has, what one brings here and whether that is a gain.
func _mine(good: String) -> Button:
	var n: int = k.cargo[good]
	if n == 0:
		return _cell(good, "ol", "", 0, null, true)
	var each := Market.sell_price(k, good)
	var cost := float(k.paid[good]) / n
	var b := _cell(good, "sot", str(n), each, Trend.tag(each / maxf(cost, 1.0) - 1.0, 20), false)
	var wanted := Market.wanted(k, k.city, good)
	if wanted > 0:
		Kit.mark(b, Loc.t("bozor.kerak", {"n": wanted}), 18, true)
	return b


## What one costs, and how that stands to the usual price.
func _theirs(good: String) -> Button:
	if not Market.in_stock(k, good):
		var none := _cell(good, "ol", "", 0, null, true)
		Kit.mark(none, Loc.t("bozor.kerak", {"n": Market.wanted(k, k.city, good)}), 18, true)
		return none
	return _cell(good, "ol", "", Market.buy_price(k, good), Trend.tag(Market.trend(k, k.city, good), 20), false)


func _cell(good: String, side: String, count: String, price: int, trend: Control, empty: bool) -> Button:
	var wide := 100.0 if k.open_goods().size() <= 10 else 90.0 # twelve goods from the East on
	var picture := Kit.picture(good, 76)
	picture.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	picture.modulate.a = 0.25 if empty else 1.0
	var lines: Array = [picture, Kit.fit(Kit.small(Kit.label(k.world.goods[good].name, "Izoh" if empty else "IzohQora", HORIZONTAL_ALIGNMENT_CENTER), 19), wide - 2.0)]
	if price > 0:
		lines.append(Kit.row([Kit.icon("tanga_qora", 24), Kit.small(Kit.label(Loc.number(price), "NomQora"), 27)], 4, BoxContainer.ALIGNMENT_CENTER))
	if trend:
		lines.append(trend)
	var b := Kit.cell(Kit.column(lines, -4, BoxContainer.ALIGNMENT_CENTER), (func() -> void: game.open(DealScreen.new(game, good, side))) if side != "" else Callable(), empty)
	b.custom_minimum_size = Vector2(wide, 160)
	if count != "":
		Kit.mark(b, count)
	return b


# --- the arrows --------------------------------------------------------------

## Why an arrow would do nothing, "" if it works.
func _can(good: String, up: bool) -> String:
	if up:
		if not Market.in_stock(k, good):
			return Loc.t("bozor.sotmaydi")
		if not k.has_room(good):
			return Loc.t("bozor.joy_yoq")
		return "" if Market.affordable(k, good) > 0 else Loc.t("bozor.pul_yoq")
	return "" if k.cargo[good] > 0 and (Market.sellable(k, good) > 0 or _bought(good) > 0) else Loc.t("bozor.sotishga_yoq")


func _bought(good: String) -> int:
	return k.today.get(good, {}).get("units", 0)


## One tap. What was bought here today goes back for what it cost, all else is sold.
func _move(good: String, up: bool) -> void:
	var why := _can(good, up)
	_fine = why == ""
	_said = why
	if not _fine:
		Sound.play("interfeys/ui_charm", 0.5)
		refresh()
		return
	var before := Tally.take(k)
	var most: int = STEPS[step] if STEPS[step] > 0 else 9999
	var name: String = k.world.goods[good].name
	var n := 0
	if up:
		n = Market.buy(k, good, most)
	elif Market.sellable(k, good) > 0:
		n = Market.sell(k, good, most)
	else:
		n = Market.give_back(k, good, most)
	_said = "%s%d %s, %s" % ["+" if up else "−", n, name, Loc.t("bozor.tanga", {"n": Loc.signed(k.money - before.money)})]
	Sound.any("tovush/tanga", 4, 0.9)
	refresh()
	_fly(good, up)
	game.tale.after(before)


## The goods go from one shelf to the other before one's eyes.
func _fly(good: String, up: bool) -> void:
	await get_tree().process_frame
	if not is_instance_valid(self) or not _columns.has(good) or not is_instance_valid(_columns[good]):
		return
	var middle: Rect2 = _columns[good].get_global_rect()
	var p := Kit.picture(good, 76)
	add_child(p)
	p.size = Vector2(76, 76)
	var from := middle.get_center() + Vector2(-38, 90 if up else -160)
	p.global_position = from
	var tween := p.create_tween().set_parallel().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	tween.tween_property(p, "global_position", from + Vector2(0, -230 if up else 230), 0.32)
	tween.tween_property(p, "modulate:a", 0.0, 0.12).set_delay(0.24)
	tween.chain().tween_callback(p.queue_free)
