class_name CaravanPanel
extends VBoxContainer
## The whole caravan in one window: animals and men, load, water, speed, the
## goods in their pockets, a row of things to do and the big tab below.
## The town and the road show the same window with other things to do.

const WIDTH := 800.0

var game: Game
var k: Karvon


## `head`: controls at the right end of the title band; `actions`:
## [picture, text, press, badge]; `tab`: [text, press]; `on_good` takes a good;
## `lit`: the picture of the action to light up, "tab" for the tab.
func _init(owner_game: Game, title: String, head: Array, actions: Array, tab: Array, on_good: Callable, lit := "") -> void:
	game = owner_game
	k = game.k
	custom_minimum_size.x = WIDTH
	add_theme_constant_override("separation", -8)
	var line: Array = [Kit.label(title, "Sarlavha"), Kit.space()]
	var band := Kit.panel("Tasma", Kit.row(line + head, 20))
	band.custom_minimum_size.y = 84
	add_child(band)
	var goods := GridContainer.new()
	goods.columns = ceili(k.open_goods().size() / 2.0)
	goods.add_theme_constant_override("h_separation", 8)
	goods.add_theme_constant_override("v_separation", 8)
	for good: String in k.open_goods():
		goods.add_child(_pocket(good, on_good))
	add_child(Kit.panel("PanelBinafsha", Kit.column([_animals(), _measures(), goods], 10)))
	var row := Kit.row([], 8)
	for a: Array in actions:
		row.add_child(Nudge.light(_action(a), a[0] == lit))
	add_child(Kit.panel("PanelNil", row))
	var go := Kit.button(tab[0], "TugmaSariq", tab[1], "tuya_qora", 88)
	go.custom_minimum_size.x = 420
	go.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	add_child(Nudge.light(go, lit == "tab"))


## Who walks in the line. What there is none of stays as a faint shape.
func _animals() -> Control:
	var row := Kit.row([], 4)
	for a: Array in [["tuya", k.camels], ["ot", k.beasts.ot], ["eshak", k.beasts.eshak], ["arava", k.beasts.arava], ["qoriqchi", k.guards], ["suv", "%d/%d" % [roundi(k.water), roundi(k.water_room())]]]:
		var c := Kit.count(a[0], str(a[1]), "Nom", 62)
		if a[1] is int and a[1] == 0:
			c.modulate.a = 0.4
		row.add_child(Kit.wide(c))
	return row


## Load as a bar, then the pace and what a day costs.
func _measures() -> Control:
	var bar := ProgressBar.new()
	bar.max_value = maxi(1, k.capacity())
	bar.value = k.load_weight()
	bar.show_percentage = false
	bar.custom_minimum_size.y = 40
	var text := Kit.small(Kit.label(Loc.t("karvon.yuk", {"n": k.load_weight(), "max": k.capacity()}), "Nom", HORIZONTAL_ALIGNMENT_CENTER), 24)
	text.set_anchors_preset(Control.PRESET_FULL_RECT)
	bar.add_child(text)
	var pace := roundi(100.0 * Road.speed(k) / k.world.map.speed)
	return Kit.row([Kit.wide(bar, 1.5), Kit.wide(_fact("tez_oq", Loc.t("karvon.tezlik", {"n": pace}))),
			Kit.wide(_fact("tanga_oq", Loc.t("karvon.kunlik", {"n": k.feed() + k.wages()})))], 16)


func _fact(picture: String, text: String) -> Control:
	return Kit.row([Kit.icon(picture, 34), Kit.small(Kit.label(text, "Izoh"), 22)], 6, BoxContainer.ALIGNMENT_CENTER)


func _pocket(good: String, on_good: Callable) -> Button:
	var n: int = k.cargo[good]
	var picture := Kit.picture(good, 74)
	picture.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	picture.modulate.a = 1.0 if n > 0 else 0.22
	var under := Kit.small(Kit.label(str(n) if n > 0 else k.world.goods[good].name, "NomQora" if n > 0 else "Izoh", HORIZONTAL_ALIGNMENT_CENTER), 26 if n > 0 else 18)
	under.modulate.a = 1.0 if n > 0 else 0.6
	var b := Kit.cell(Kit.column([picture, under], -6, BoxContainer.ALIGNMENT_CENTER), on_good.bind(good) if on_good.is_valid() else Callable(), n == 0)
	b.custom_minimum_size = Vector2(100, 108)
	return Kit.wide(b)


func _action(a: Array) -> Button:
	var picture := Kit.picture(a[0], 70)
	picture.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	var b := Kit.cell(Kit.column([picture, Kit.fit(Kit.small(Kit.label(a[1], "NomQora", HORIZONTAL_ALIGNMENT_CENTER), 22), 126.0)], -4, BoxContainer.ALIGNMENT_CENTER), a[2])
	b.custom_minimum_size = Vector2(100, 108)
	if a.size() > 3 and a[3] != "":
		Kit.mark(b, a[3])
	return Kit.wide(b)
