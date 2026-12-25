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
	if q.get("home"):
		game.at_home()
	var i := await game.ask(title, words.say, choices)
	if i >= ends.size():
		if q.get("home"):
			game.come_to_town()
		return
	if dear:
		Story.start(k, id)
	var picked: String = ends[maxi(i, 0)]
	if q.ends[picked].has("play"):
		picked = await _played(id, picked)
		if picked == "":
			k.quests.erase(id) # another time
			return
	var before := Tally.take(k)
	var text := await _fight(id, picked) if q.ends[picked].has("fight") else Story.finish(k, id, picked)
	var end: String = k.quests[id].end
	var more: Array = words.ends[picked].say if end == picked else words.ends[picked].say + words.ends[end].say
	told.append(id)
	if q.get("home"):
		game.at_home() # and there it stands, as it is now
	await game.result(title, text, before, more)
	if q.get("home"):
		game.come_to_town()
	await settle_if_met()
	game.save()


## The end is won or lost by the player's own hand. A lost one leads to
## another end ("else"), or can be tried again at once ("again"): "" is later.
func _played(id: String, picked: String) -> String:
	var spec: Dictionary = k.world.story.quests[id].ends[picked]
	while true:
		var how := await Play.run(game, spec.play)
		if how == Play.GOOD:
			return spec.get("win", picked)
		if how != Play.BAD:
			return picked # left to luck: the end throws its own dice
		if spec.has("else"):
			return spec.else
		var i := await game.ask(k.world.story.quests[id].title, [{"who": "", "text": spec.again}],
				[{"text": Loc.t("oyin.yana")}, {"text": Loc.t("keyinroq"), "kind": "TugmaKul"}])
		if i != 0:
			return ""
	return ""


## A night of a quest that is under way: once, in the land where it belongs.
func night(zone: String) -> void:
	for id: String in k.quests:
		var spec: Dictionary = k.world.story.quests[id].get("night", {})
		if spec.is_empty() or k.quests[id].done or not zone in spec.zones or k.flags.get(spec.play) or k.state != Karvon.State.ROAD:
			continue
		k.flags[spec.play] = true
		await game.say(k.world.story.quests[id].title, spec.say)
		await Play.run(game, spec.play)
		var before := Tally.take(k)
		Effects.apply(k, spec.fx)
		await game.result(k.world.story.quests[id].title, spec.text, before, spec.after)
		return


## Swords in a quest: the same fight as on the road, only the price is written
## in the quest. Returns what the player reads.
func _fight(id: String, picked: String) -> String:
	var end: Dictionary = k.world.story.quests[id].ends[picked]
	var foes: Array = game.talk.quests[id].say.filter(func(l: Dictionary) -> bool: return l.who == "qora_bori" or k.world.story.bosses.has(l.who))
	var chief: String = game.model(foes[0].who) if not foes.is_empty() else ""
	var camp := Vector2.INF
	if end.get("camp", false): # we go to them
		camp = game.world.rider.place + Vector2.from_angle(game.world.rider.heading) * 22.0
	else:
		game.world.stage.block(int(end.fight), chief if chief != "" else "qaroqchi")
	var out := await Fight.battle(game, int(end.fight), chief, camp)
	if not out.fought:
		return Story.finish(k, id, picked)
	Bandits.hurt_men(k, out.fallen)
	k.grudge = 0 if out.won else k.grudge + 1
	return Story.finish(k, id, end.yes if out.won else end.no)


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
		return Loc.t("qaroqchi.duel_izoh", {"n": int(end.fight)}) + ("" if hint == "" else ". " + hint)
	if chance < 0.0:
		return hint
	var odds := Loc.t("ehtimol", {"p": roundi(clampf(chance, 0.0, 1.0) * 100.0)})
	return odds if hint == "" else odds + ". " + hint


## Quests that ended by themselves: goods sold, an order filled, a day too late.
func report(before: Dictionary) -> void:
	await game.stops.lord.news()
	for id: String in k.quests:
		if not k.quests[id].done or id in told:
			continue
		told.append(id)
		var q: Dictionary = k.world.story.quests[id]
		var end: String = k.quests[id].end
		await game.result(q.title, q.ends[end].text, before, game.talk.quests[id].ends.get(end, {}).get("say", []))
		before = Tally.take(k)


## A step up among merchants is told on the square, before everybody.
func promote() -> void:
	if not Estate.rise(k):
		return
	var spec: Dictionary = k.world.mulk.titles[k.title]
	game.later(func() -> void:
		Sound.play("tovush/shox")
		await game.say(Loc.t("mulk.yangi_martaba", {"nom": spec.name}), game.talk.titles[k.title - 1], spec.opens)
		game.save())


## A window has changed something: tell what came of it.
func after(before: Dictionary) -> void:
	promote()
	if k.quests.keys().any(func(id: String) -> bool: return k.quests[id].done and not id in told):
		game.later(report.bind(before))
