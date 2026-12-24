class_name Fight
extends RefCounted
## A fight from the first cry to the last man standing. The chance is known
## before it, moves with what the player reads in the enemy, and is rolled once.

const SECONDS := [3.2, 2.7, 2.3] # to look and to answer, shorter every time
const CHIEF := 0.4 # a chief is quicker by so much


## `chance` tells it now, `roll` decides and returns true for a win.
static func play(game: Game, men: int, chief: bool, chance: Callable, roll: Callable) -> bool:
	var stage := game.world.stage
	var k := game.k
	game.held = true
	game.hud.visible = false
	k.bonus.erase("edge")
	Sound.play("tovush/qilich_sugurish")
	await stage.charge(men)
	var screen := FightScreen.new(game, chance)
	game.open(screen)
	var moves := Bandits.moves(k)
	for i in moves.size():
		stage.tell(moves[i])
		# The strong man has seen many fights: he calls out the first one
		screen.warn(Loc.t("jang.bahrom", {"nima": Loc.t("jang." + moves[i])}) if i == 0 and k.flags.get("bahrom") else Loc.t("jang.qara"))
		var answer: String = await screen.ask(SECONDS[i] - (CHIEF if chief else 0.0))
		var how := Bandits.read(k, moves[i], answer)
		Sound.any("tovush/qilich_zarba", 3)
		screen.show_result(how, moves[i])
		await stage.reply(moves[i], answer, how)
	game.close(screen)
	game.hud.visible = false
	var won: bool = roll.call()
	var blows := game.create_tween().set_loops(3)
	blows.tween_interval(0.45)
	blows.tween_callback(func() -> void: Sound.any("tovush/qilich_zarba", 3))
	await stage.decide(won)
	game.held = false
	return won
