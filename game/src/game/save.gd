class_name Save
extends RefCounted
## One saved journey in one file. A new save replaces the old one only when it
## is written completely, so a dead battery never leaves half a file.

const FILE := "user://karvon.sav"
const SUHO := "user://suho.sav" # the other game has its own


static func write(k: Karvon, extra: Dictionary) -> bool:
	var to := FILE if not Outlaw.on(k) else SUHO
	var file := FileAccess.open(to + ".new", FileAccess.WRITE)
	if file == null:
		return false
	file.store_var({"format": 1, "karvon": k.to_save(), "extra": extra})
	var ok := file.get_error() == OK
	file.close()
	if not ok:
		return false
	return DirAccess.rename_absolute(to + ".new", to) == OK


## {k, extra} or {} if there is nothing to go on with.
static func read(world: Dictionary, which := FILE) -> Dictionary:
	if not exists(which):
		return {}
	var file := FileAccess.open(which, FileAccess.READ)
	var data: Variant = file.get_var()
	if not data is Dictionary or data.get("format") != 1:
		return {}
	return {"k": Karvon.from_save(world, data.karvon), "extra": data.extra}


static func exists(which := FILE) -> bool:
	return FileAccess.file_exists(which)


static func erase(which := FILE) -> void:
	if exists(which):
		DirAccess.remove_absolute(which)
