class_name HaggleScreen
extends Screen
## The handshake. The dallol shakes both hands; the merchant's face tells how
## far he will go. Two refusals and it is over.

var side: String
var good: String
var count: int
var mood := 0
var said := ""
var over := false
var _start := 0


func _init(owner_game: Game, which: String, what: String, how_many: int) -> void:
	super(owner_game)
	side = which
	good = what
	count = how_many
	_start = Market.quote(k, side, good, count).total
	mood = Deals.shake(k, side, good)
	said = Loc.t("qol.yuz%d" % mood)


func _build() -> void:
	var face := Face.new(mood, over)
	face.custom_minimum_size = Vector2(420, 420)
	var goods: Dictionary = k.world.goods[good]
	var body: Array = [
		Kit.label(Loc.t("qol.sot" if side == "sot" else "qol.ol", {"n": count, "mol": goods.name.to_lower()}), "NomQora"),
		Kit.para(said, "MatnQora"), Kit.space(4)]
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
	frame(Loc.t("qol.nom"), Kit.row([Kit.space(), face, Kit.tall(Kit.wide(paper, 1.6)), Kit.space()], 24), purse(), over)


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


## The merchant, drawn in felt: turban, brows, eyes and moustache do the talking.
class Face extends Control:
	var mood := 1
	var done := false

	func _init(m: int, over: bool) -> void:
		mood = m
		done = over
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var s := minf(size.x, size.y) / 420.0
		draw_set_transform(size / 2.0, 0.0, Vector2(s, s))
		var skin := Color("#C98A5E")
		var dark := Color("#8F5636")
		draw_circle(Vector2(0, 8), 206, Kit.BLUE)
		draw_arc(Vector2(0, 8), 196, 0, TAU, 80, Color(Kit.LIGHT, 0.85), 3.0, true)
		# coat and collar
		draw_colored_polygon(PackedVector2Array([Vector2(-150, 150), Vector2(-60, 110), Vector2(60, 110), Vector2(150, 150), Vector2(120, 180), Vector2(60, 205), Vector2(0, 212), Vector2(-60, 205), Vector2(-120, 180)]), Kit.GREEN)
		draw_colored_polygon(PackedVector2Array([Vector2(-46, 112), Vector2(0, 176), Vector2(46, 112)]), Kit.LIGHT)
		# head
		draw_set_transform(size / 2.0 + Vector2(0, 14) * s, 0.0, Vector2(s * 0.86, s))
		draw_circle(Vector2(0, 10), 108, skin)
		draw_set_transform(size / 2.0, 0.0, Vector2(s, s))
		draw_circle(Vector2(-94, 34), 18, dark)
		draw_circle(Vector2(94, 34), 18, dark)
		# beard
		var beard := PackedVector2Array()
		for i in 25:
			var a := PI * i / 24.0
			beard.append(Vector2(cos(a) * 92, 44 + sin(a) * (96 + 8 * sin(i * 2.4))))
		draw_colored_polygon(beard, Kit.DARK)
		# turban
		for i in 5:
			var y := -62.0 - i * 21.0
			var w := 118.0 - i * i * 5.0
			_band(Vector2(0, y), w, 30, Kit.LIGHT if i % 2 == 0 else Color("#CFC6CC"))
		draw_circle(Vector2(0, -150), 20, Kit.RED)
		# eyes and brows
		var squint: float = [0.55, 0.85, 0.45][mood]
		var tilt: float = [13.0, 0.0, -9.0][mood]
		for side: float in [-1.0, 1.0]:
			draw_set_transform(size / 2.0 + Vector2(side * 38, 6) * s, 0.0, Vector2(s, s * squint))
			draw_circle(Vector2.ZERO, 15, Kit.LIGHT)
			draw_circle(Vector2(0, 0), 9, Kit.DARK)
			draw_set_transform(size / 2.0, 0.0, Vector2(s, s))
			draw_line(Vector2(side * 16, -20 + tilt), Vector2(side * 64, -22 - tilt * 0.6), Kit.DARK, 11, true)
		# nose, moustache, mouth
		draw_line(Vector2(0, 8), Vector2(8, 40), dark, 9, true)
		draw_line(Vector2(8, 40), Vector2(-8, 42), dark, 8, true)
		var curl: float = [14.0, 2.0, -12.0][mood]
		for side: float in [-1.0, 1.0]:
			draw_polyline(PackedVector2Array([Vector2(0, 56), Vector2(side * 26, 60), Vector2(side * 56, 60 + curl)]), Color("#3A2A33"), 15, true)
		var mouth := PackedVector2Array()
		for i in 9:
			var x := -24.0 + i * 6.0
			mouth.append(Vector2(x, 82 - (1.0 - pow(x / 24.0, 2)) * [9.0, 0.0, -13.0][mood]))
		draw_polyline(mouth, Color("#D9857A"), 7, true)

	func _band(at: Vector2, half: float, thick: float, color: Color) -> void:
		draw_line(at - Vector2(half - thick / 2, 0), at + Vector2(half - thick / 2, 0), color, thick)
		draw_circle(at - Vector2(half - thick / 2, 0), thick / 2, color)
		draw_circle(at + Vector2(half - thick / 2, 0), thick / 2, color)
