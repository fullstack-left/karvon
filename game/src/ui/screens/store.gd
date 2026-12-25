class_name StoreScreen
extends MarketScreen
## The store of one's own inn, used like the bazaar: above the camels, below
## the shelves. Nothing is paid, the same arrows move the goods.


func _shelf_words() -> Array:
	return [Loc.t("mulk.ombor_nom", {"n": Estate.stored_weight(k, k.city), "max": Estate.store_room(k, k.city)}), Loc.t("mulk.ombor_izoh"), Loc.t("mulk.ombor_strelka"), Loc.t("mulk.ombor_sarlavha", {"shahar": game.place_name(k.city)})]


func _mine(good: String) -> Button:
	var n: int = k.cargo[good]
	return _cell(good, "", str(n) if n > 0 else "", 0, null, n == 0)


func _theirs(good: String) -> Button:
	var n := Estate.stored(k, k.city, good)
	return _cell(good, "", str(n) if n > 0 else "", 0, null, n == 0)


func _can(good: String, up: bool) -> String:
	if up:
		if Estate.stored(k, k.city, good) == 0:
			return Loc.t("mulk.omborda_yoq")
		return "" if k.has_room(good) else Loc.t("bozor.joy_yoq")
	if k.cargo[good] == 0:
		return Loc.t("bozor.sotishga_yoq")
	return "" if Estate.stored_weight(k, k.city) + int(k.world.goods[good].weight) <= Estate.store_room(k, k.city) else Loc.t("mulk.ombor_toldi")


func _move(good: String, up: bool) -> void:
	var why := _can(good, up)
	_fine = why == ""
	_said = why
	if not _fine:
		Sound.play("interfeys/ui_charm", 0.5)
		refresh()
		return
	var most: int = STEPS[step] if STEPS[step] > 0 else 9999
	var n := _take(good, up, most)
	_said = "%s%d %s" % ["+" if up else "−", n, k.world.goods[good].name]
	Sound.any("tovush/qop", 2, 0.9)
	refresh()
	_fly(good, up)


func _take(good: String, up: bool, most: int) -> int:
	return Estate.take_out(k, good, most) if up else Estate.put_in(k, good, most)
