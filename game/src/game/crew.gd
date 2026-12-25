class_name Crew
extends RefCounted
## Who walks and who rides behind Oqbosh: the numbers of the rules turned into
## animals and faces.


## As many animals as the caravan has, with bales as it is loaded: [[coat,
## loaded, wheels], ...]. Horses go first, for those who look out; the carts
## close the line.
static func animals(k: Karvon) -> Array:
	if Outlaw.on(k):
		return Band.animals(k)
	var line: Array = []
	for i in int(k.beasts.ot):
		line.append([["ot_saman", "ot_jiyron", "ot_qora"][i % 3], false])
	var others := int(k.beasts.eshak + k.beasts.arava)
	var camels := mini(k.camels - 1, Caravan.MOST - line.size() - others)
	var full := ceili(k.fullness() * (camels + others)) # so many carry something
	for i in camels:
		line.append([["oddiy", "toq", "oddiy"][i % 3], i < full])
	for i in int(k.beasts.eshak):
		line.append([["eshak_kulrang", "eshak_qongir"][i % 2], camels + i < full])
	for i in int(k.beasts.arava):
		line.append(["ot_jiyron", full > 0, true])
	return line.slice(0, 1) if k.state == Karvon.State.TOWN else line


## [who, model], the leader first. `face` gives the model of a name.
static func people(k: Karvon, face: Callable) -> Array:
	if Outlaw.on(k):
		return Band.people(k)
	var list: Array = [["sanjar", face.call("sanjar")]]
	for who: String in ["xolmat", "bahrom", "oytoldi", "salim"]:
		if k.flags.get(who):
			list.append([who, face.call(who)])
	for i in mini(k.guards, 4):
		list.append(["", ["qoriqchi", "qoriqchi_2"][i % 2]])
	return list


## Everybody in line behind the leader, and he on what he rides.
static func muster(game: Game) -> void:
	var line := game.world.caravan
	line.saddle("ot_qora" if Outlaw.on(game.k) else "oqbosh")
	line.line_up(animals(game.k))
	line.crew(game.crew())
