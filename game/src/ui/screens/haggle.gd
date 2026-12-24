class_name HaggleScreen
extends Screen
## The handshake. The dallol shakes both hands; the merchant's face and the way
## he stands tell how far he will go. Two refusals and it is over.

var side: String
var good: String
var count: int
var mood := 0
var said := ""
var over := false
var _start := 0


func _init(owner_game: Game, which: String, what: String, how_many: int) -> void:
	super(owner_game)
	in_the_open = true
	side = which
	good = what
	count = how_many
	_start = Market.quote(k, side, good, count).total
	mood = Deals.shake(k, side, good)
	said = Loc.t("qol.yuz%d" % mood)


func _build() -> void:
	game.world.stage.bargain(["savdogar", "savdogar_2"][hash(k.city + good) % 2], mood, over and mood > 0)
	var goods: Dictionary = k.world.goods[good]
	var body: Array = [
		Kit.label(Loc.t("qol.sot" if side == "sot" else "qol.ol", {"n": count, "mol": goods.name.to_lower()}), "NomQora"),
		Kit.para(said, "MatnQora")]
	var now: int = Market.quote(k, side, good, count).total
	if over:
		body.append(Kit.label(Loc.t("qol.natija"), "MatnQora"))
		body.append(Kit.label(Loc.signed(absi(now - _start)), "Foyda" if now != _start else "RaqamQora"))
		body.append(Kit.button(Loc.t("qol.tamom"), "", close, "", 84))
	else:
		var hand := Kit.row([], 10)
		for p: int in k.world.haggle.asks:
			var gain := absi(roundi(_start * p / 100.0))
			var b := Kit.button("%d%%" % p, "TugmaSariq", _ask.bind(p), "", 96)
			hand.add_child(Kit.wide(Kit.column([b, Kit.label(Loc.t("qol.tanga", {"n": gain}), "IzohQora", HORIZONTAL_ALIGNMENT_CENTER)], 0)))
		body.append(Kit.label(Loc.t("qol.sora", {"n": k.haggle.tries}), "IzohQora"))
		body.append(hand)
	var paper := Kit.panel("PanelOq", Kit.column(body, 12))
	paper.custom_minimum_size.x = 610
	paper.size_flags_vertical = Control.SIZE_SHRINK_END
	frame(Loc.t("qol.nom"), Kit.row([Kit.space(), paper], 0), purse(), over, true)


func _ask(percent: int) -> void:
	Sound.any("tovush/qop", 2, 0.8)
	match Deals.ask(k, percent):
		"ha":
			said = Loc.t("qol.ha", {"n": percent})
			over = true
			mood = 2
		"yoq":
			said = Loc.t("qol.yoq")
			mood = maxi(0, mood - 1)
		"tamom":
			said = Loc.t("qol.tamom_soz")
			over = true
			mood = 0
	refresh()


func back() -> void:
	if over:
		close()
