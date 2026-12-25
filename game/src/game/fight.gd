class_name Fight
extends RefCounted
## Swords, from the first cry to the last man standing. Either the player leads
## the battle himself (Battle), or his men settle it by the number he was shown.


## `chief`: the model of a chief or "". `camp`: we attack them there. `kind`: see
## Battle.mode.
## Returns {won, fought, lost: 0..1 of the load, fallen: guards, beaten}.
static func battle(game: Game, size: int, chief: String, camp := Vector2.INF, kind := "", towers := 0) -> Dictionary:
	var world := game.world
	var place := world.rider.place
	var way := world.rider.heading
	world.stage.clear()
	game.held = true
	game.hud.visible = false
	world.timeless = true
	if world.clock.sun().y < 0.3:
		world.show_hour(66.0)
	world.spots.rouse()
	var b := Battle.new(game, size, chief, camp, null, kind)
	b.towers = towers
	world.caravan.visible = false
	world.rider.visible = false
	world.add_child(b)
	var screen := BattleScreen.new(game, b)
	game.open(screen)
	Sound.play("tovush/shox")
	Sound.play("tovush/qilich_sugurish")
	screen.says(Loc.t({"himoya": "jangda.boshla", "uya": "jangda.uya"}.get(b.mode, "jangda." + b.mode)), Kit.YELLOW, 3.0)
	b.over.connect(func(_won: bool) -> void: screen.over.emit())
	await screen.over
	var out := {"won": b._won, "fought": not screen.skipped, "lost": b.lost(), "fallen": b.fallen, "beaten": b.beaten}
	game.close(screen)
	b.queue_free()
	world.caravan.visible = true
	world.rider.visible = true
	world.timeless = false
	world.show_hour(-1.0)
	game.stand_on_road(place, way)
	game.held = false
	return out


## The men fight without him: they run together, and the number is thrown.
static func quick(game: Game, men: int, roll: Callable) -> bool:
	var stage := game.world.stage
	game.held = true
	game.hud.visible = false
	Sound.play("tovush/qilich_sugurish")
	await stage.charge(men)
	var won: bool = roll.call()
	var blows := game.create_tween().set_loops(3)
	blows.tween_interval(0.45)
	blows.tween_callback(func() -> void: Sound.any("tovush/qilich_zarba", 3))
	await stage.decide(won)
	game.held = false
	return won
