class_name GoodScreen
extends Screen
## One good, looked at on the way: what it cost and where it sells best.

var good: String


func _init(owner_game: Game, what: String) -> void:
	super(owner_game)
	good = what


func _build() -> void:
	var spec: Dictionary = k.world.goods[good]
	var n: int = k.cargo[good]
	var facts: Array = [Kit.para(Loc.t("mol." + good), "MatnQora"), HSeparator.new(),
		Kit.label(Loc.t("mol.vazni", {"n": int(spec.weight)}), "IzohQora")]
	if n > 0:
		facts.append(Kit.label(Loc.t("mol.tannarx", {"n": roundi(float(k.paid[good]) / n)}), "IzohQora"))
	for c: String in k.open_cities():
		facts.append(Kit.row([Kit.wide(Kit.label(game.place_name(c), "MatnQora")),
				Kit.icon("tanga_qora", 32), Kit.label(Loc.number(roundi(Market.estimate(k, c, good, k.day + 3))), "NomQora")], 8))
	popup(spec.name, good, Loc.t("mol.senda", {"n": n}), Kit.column(facts, 8), 760)
