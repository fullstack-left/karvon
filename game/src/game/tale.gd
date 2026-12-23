class_name Tale
extends RefCounted
## Carries the quests through the windows: who speaks, what can be chosen, how
## it ended. The books are kept by Story; the words are in data/talk.json.

var game: Game
var k: Karvon
var told: Array = [] # finished quests the player has read about


func _init(owner_game: Game, already: Array) -> void:
	game = owner_game
	k = game.k
	told = already


## Every scene that can begin at this place now.
func scenes(place: String) -> void:
	for id: String in Story.open(k, place):
		if id != "1.2":
			await quest(id)


## Quests of this town the player can walk up to.
func people() -> Array:
	return Story.open(k, k.city)


## One quest from the first word to the last. A quest that costs money can be
## put off; everything else begins at once.
func quest(id: String) -> void:
	if not id in Story.open(k, k.world.story.quests[id].place):
		return
	var q: Dictionary = k.world.story.quests[id]
	var words: Dictionary = game.talk.quests[id]
	var title: String = q.title
	var dear: bool = q.get("need", {}).has("money") or q.get("need", {}).has("debt")
	if not dear:
		Story.start(k, id)
	if q.has("wait"):
		await game.say(title, words.say)
		game.hud.note(q.journal, "buyurtma")
		game.save()
		return
	var ends: Array = q.ends.keys().filter(func(e: String) -> bool: return not q.ends[e].get("hidden"))
	var choices: Array = []
	for e: String in ends:
		var w: Dictionary = words.ends[e]
		choices.append({
			"text": w.get("label", Loc.t("davom")), "hint": _odds(q.ends[e], w.get("hint", "")),
			"open": Effects.fits(k, q.ends[e].get("need", {})), "kind": "" if choices.is_empty() else "TugmaNil"})
	if dear:
		choices.append({"text": Loc.t("keyinroq"), "kind": "TugmaKul"})
	if choices.size() == 1 and not words.ends[ends[0]].has("label"):
		choices = []
	var i := await game.ask(title, words.say, choices)
	if i >= ends.size():
		return
	if dear:
		Story.start(k, id)
	var before := Tally.take(k)
	var picked: String = ends[maxi(i, 0)]
	var text := Story.finish(k, id, picked)
	var end: String = k.quests[id].end
	var more: Array = words.ends[picked].say if end == picked else words.ends[picked].say + words.ends[end].say
	told.append(id)
	await game.result(title, text, before, more)
	await settle_if_met()
	game.save()


## A scene may end with riders on the horizon.
func settle_if_met() -> void:
	if k.state in [Karvon.State.WARNING, Karvon.State.BANDITS, Karvon.State.EVENT]:
		await game.settle()


## Chances belong on the button, before the choice.
func _odds(end: Dictionary, hint: String) -> String:
	var chance := -1.0
	if end.has("p"):
		chance = Events.chance(k, end)
	elif end.has("fight"):
		chance = Bandits.duel_chance(k, int(end.fight))
	if chance < 0.0:
		return hint
	var odds := Loc.t("ehtimol", {"p": roundi(clampf(chance, 0.0, 1.0) * 100.0)})
	return odds if hint == "" else odds + ". " + hint


## Quests that ended by themselves: goods sold, an order filled, a day too late.
func report(before: Dictionary) -> void:
	for id: String in k.quests:
		if not k.quests[id].done or id in told:
			continue
		told.append(id)
		var q: Dictionary = k.world.story.quests[id]
		var end: String = k.quests[id].end
		await game.result(q.title, q.ends[end].text, before, game.talk.quests[id].ends.get(end, {}).get("say", []))
		before = Tally.take(k)


## A window has changed something: tell what came of it.
func after(before: Dictionary) -> void:
	if k.quests.keys().any(func(id: String) -> bool: return k.quests[id].done and not id in told):
		game.later(report.bind(before))
