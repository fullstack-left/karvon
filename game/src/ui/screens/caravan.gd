class_name CaravanScreen
extends Screen
## The caravan looked over on the way: nothing is traded, only counted.


func _build() -> void:
	var panel := CaravanPanel.new(game, Loc.t("karvon.nom"), [Kit.label(Loc.t("kun", {"n": k.day})), Kit.tag("tanga_oq", Loc.number(k.money)), closer()], [
		["xarita", Loc.t("xarita"), func() -> void: game.open(MapScreen.new(game))],
		["kundalik", Loc.t("shahar.kundalik"), func() -> void: game.open(JournalScreen.new(game)), str(k.points()) if k.points() > 0 else ""],
		["yol", Loc.t("qonish"), _camp],
	], [Loc.t("davom"), close], func(good: String) -> void: game.open(GoodScreen.new(game, good)))
	centred(panel)


func _camp() -> void:
	close()
	game.stops.camp()
