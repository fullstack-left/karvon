class_name Leader
extends RefCounted
## The hired guide as the game sees him: he rides ahead for one trip, says a
## word now and then, and can bring the caravan to the gate without the player.
## The man himself is world/guide.gd, his price and his use core/beasts.gd.

var game: Game
var k: Karvon


func _init(owner_game: Game) -> void:
	game = owner_game
	k = game.k


## He rides ahead as long as the trip lasts.
func follow() -> void:
	game.touch.pilot = Callable()
	if not Beasts.has_guide(k) or k.state == Karvon.State.TOWN:
		game.world.guide.stop()
		return
	game.world.guide.start(Land.path(k.world.map, k.guide.road, k.guide.from), k.guide.who, game.model(k.guide.who))
	game.touch.pilot = game.world.guide.steer


## A word while riding, in the strip below.
func says(when: String) -> void:
	var lines: Array = game.talk.guide[k.guide.who][when]
	game.hud.note("%s: %s" % [game.talk.people[k.guide.who].name, lines[randi() % lines.size()]])


## Watching is for those who want to: the guide brings the caravan to the end
## of the road, and the map shows it in a few seconds. What happens on the way
## still happens, and the player still decides.
func skip() -> void:
	if game.busy or not Beasts.has_guide(k) or k.state != Karvon.State.ROAD:
		return
	if not game.trip.hand_over(k.guide.road, k.guide.from):
		game.hud.note(Loc.t("yolboshchi.uzoq"), "xavf", false)
		return
	var along: float = Land.nearest(k.trip.line, game.world.rider.place).along
	game.world.guide.stop()
	game.touch.pilot = Callable()
	var map := MapScreen.new(game)
	game.open(map)
	map.run(along)
