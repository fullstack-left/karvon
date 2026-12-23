class_name Save
extends RefCounted
## One saved journey in one file. A new save replaces the old one only when it
## is written completely, so a dead battery never leaves half a file.

const FILE := "user://karvon.sav"


static func write(k: Karvon, extra: Dictionary) -> bool:
	var file := FileAccess.open(FILE + ".new", FileAccess.WRITE)
	if file == null:
		return false
	file.store_var({"format": 1, "karvon": k.to_save(), "extra": extra})
	var ok := file.get_error() == OK
	file.close()
	if not ok:
		return false
	return DirAccess.rename_absolute(FILE + ".new", FILE) == OK


## {k, extra} or {} if there is nothing to go on with.
static func read(world: Dictionary) -> Dictionary:
	if not exists():
		return {}
	var file := FileAccess.open(FILE, FileAccess.READ)
	var data: Variant = file.get_var()
	if not data is Dictionary or data.get("format") != 1:
		return {}
	return {"k": Karvon.from_save(world, data.karvon), "extra": data.extra}


static func exists() -> bool:
	return FileAccess.file_exists(FILE)


static func erase() -> void:
	if exists():
		DirAccess.remove_absolute(FILE)
