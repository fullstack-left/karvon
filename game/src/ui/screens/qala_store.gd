class_name QalaStore
extends StoreScreen
## The store of the fort. What is left here its bazaar sells little by little.


func _shelf_words() -> Array:
	return [Loc.t("mulk.ombor_nom", {"n": int(Fort.stored_all(k)), "max": int(Fort.step(k).room)}), Loc.t("qala.ombor_izoh"), Loc.t("mulk.ombor_strelka"), game.place_name(k.fort.site)]


func _theirs(good: String) -> Button:
	var n := Fort.stored(k, good)
	return _cell(good, "", str(n) if n > 0 else "", 0, null, n == 0)


func _can(good: String, up: bool) -> String:
	if up:
		if Fort.stored(k, good) == 0:
			return Loc.t("mulk.omborda_yoq")
		return "" if k.has_room(good) else Loc.t("bozor.joy_yoq")
	if k.cargo[good] == 0:
		return Loc.t("bozor.sotishga_yoq")
	return "" if Fort.room(k) >= 1.0 else Loc.t("mulk.ombor_toldi")


func _take(good: String, up: bool, most: int) -> int:
	return Fort.fetch(k, good, most) if up else Fort.leave(k, good, most)
