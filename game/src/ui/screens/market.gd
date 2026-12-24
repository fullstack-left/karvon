class_name MarketScreen
extends Screen
## The bazaar: above, what the caravan carries; below, what the town sells.
## The same good stands in the same column. A tap opens the deal.


func _build() -> void:
	var inn := Kit.button(Loc.t("shahar.saroy"), "TugmaKul", func() -> void: game.open(InnScreen.new(game)), "", 60)
	Kit.small(inn, 24)
	var all := Kit.column([
		_shelf("PanelBinafsha", Loc.t("bozor.karvonim"), Loc.t("bozor.karvonim_izoh"), _mine),
		_shelf("PanelNil", Loc.t("bozor.shaharda", {"shahar": game.place_name(k.city)}), Loc.t("bozor.shaharda_izoh"), _theirs)], 6)
	frame(Loc.t("bozor.nom", {"shahar": game.place_name(k.city)}), all, purse() + [inn])


func _shelf(kind: String, title: String, note: String, cell: Callable) -> Control:
	var row := Kit.row([], 6)
	for good: String in k.world.goods:
		row.add_child(Kit.wide(cell.call(good)))
	var head := Kit.row([Kit.label(title, "Nom"), Kit.wide(Kit.small(Kit.label(note, "Izoh", HORIZONTAL_ALIGNMENT_RIGHT), 22))], 12)
	return Kit.tall(Kit.panel(kind, Kit.column([head, Kit.tall(row)], 4)))


## How many the caravan has, what one brings here and whether that is a gain.
func _mine(good: String) -> Button:
	var n: int = k.cargo[good]
	if n == 0:
		return _cell(good, "ol", "", 0, [], true)
	var each := Market.sell_price(k, good)
	var gain := each - roundi(float(k.paid[good]) / n)
	var last := Kit.small(Kit.label(Loc.t("bozor.foyda" if gain >= 0 else "bozor.zarar", {"n": absi(gain)}), "Foyda" if gain >= 0 else "Zarar", HORIZONTAL_ALIGNMENT_CENTER), 19)
	var b := _cell(good, "sot", str(n), each, [last], false)
	var wanted := Market.wanted(k, k.city, good)
	if wanted > 0:
		Kit.mark(b, Loc.t("bozor.kerak", {"n": wanted}), 18, true)
	return b


## What one costs, and how that stands to the usual price.
func _theirs(good: String) -> Button:
	if not Market.in_stock(k, good):
		var none := _cell(good, "ol", "", 0, [], true)
		Kit.mark(none, Loc.t("bozor.kerak", {"n": Market.wanted(k, k.city, good)}), 18, true)
		return none
	var usual := Market.usual(k.world, k.city, good)
	var now := Market.price(k, k.city, good)
	var word := Kit.small(Kit.label(Loc.t("bozor.odatda", {"n": roundi(usual)}), "IzohQora"), 17)
	var last := Kit.row([word], 0, BoxContainer.ALIGNMENT_CENTER)
	if absf(now / usual - 1.0) > 0.04:
		var arrow := Kit.icon("oshdi_oq" if now > usual else "tushdi_oq", 26)
		arrow.modulate = Kit.RED if now > usual else Kit.GREEN
		last.add_child(arrow)
	return _cell(good, "ol", "", Market.buy_price(k, good), [last], false)


func _cell(good: String, side: String, count: String, price: int, more: Array, empty: bool) -> Button:
	var picture := Kit.picture(good, 88)
	picture.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	picture.modulate.a = 0.25 if empty else 1.0
	var name := Kit.small(Kit.label(k.world.goods[good].name, "Izoh" if empty else "IzohQora", HORIZONTAL_ALIGNMENT_CENTER), 19)
	var lines: Array = [picture, name]
	if price > 0:
		lines.append(Kit.row([Kit.icon("tanga_qora", 24), Kit.small(Kit.label(Loc.number(price), "NomQora"), 27)], 4, BoxContainer.ALIGNMENT_CENTER))
	var b := Kit.cell(Kit.column(lines + more, -5, BoxContainer.ALIGNMENT_CENTER), func() -> void: game.open(DealScreen.new(game, good, side)), empty)
	b.custom_minimum_size = Vector2(100, 190)
	if count != "":
		Kit.mark(b, count)
	return b

