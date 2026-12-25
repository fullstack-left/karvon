class_name Options
extends RefCounted
## What the player has set for this phone, kept apart from the journey.

const FILE := "user://sozlama.cfg"

static var sound := 0.8
static var music := 0.6
static var turn := 1.0 # how fast a drag turns the camera
static var right_stick := false
static var fps := "-" in str(ProjectSettings.get_setting("application/config/version")) # test builds have a number after the dash
static var eased := 0 # what Guard had to take off, see there
static var language := "" # "": not chosen yet, what the phone speaks
static var player := "" # what his friends read over his head
static var quality := -1 # -1: whatever fits the device, else a level of Quality


static func load_file() -> void:
	var file := ConfigFile.new()
	if file.load(FILE) == OK:
		sound = file.get_value("ovoz", "sadolar", sound)
		music = file.get_value("ovoz", "musiqa", music)
		turn = file.get_value("boshqaruv", "kamera", turn)
		right_stick = file.get_value("boshqaruv", "ong_qol", right_stick)
		fps = file.get_value("ekran", "fps", fps)
		quality = file.get_value("ekran", "sifat", quality)
		eased = file.get_value("ekran", "yengillatish", eased)
		player = str(file.get_value("birga", "ism", player)).left(14)
		language = file.get_value("ekran", "til", "uz") # before there were others it was Uzbek
	if language == "":
		language = "uz" if Save.exists() else Loc.native()


static func save_file() -> void:
	var file := ConfigFile.new()
	file.set_value("ovoz", "sadolar", sound)
	file.set_value("ovoz", "musiqa", music)
	file.set_value("boshqaruv", "kamera", turn)
	file.set_value("boshqaruv", "ong_qol", right_stick)
	file.set_value("ekran", "fps", fps)
	file.set_value("ekran", "sifat", quality)
	file.set_value("ekran", "yengillatish", eased)
	file.set_value("ekran", "til", language)
	file.set_value("birga", "ism", player)
	file.save(FILE)


## Every text in the chosen language, at once and without a new start.
static func speak(game: Game) -> void:
	Loc.use(language)
	if language != "uz" or game.hud: # what was just read is Uzbek already
		Loc.put(game.data, Karvon.load_world())
		Loc.put(game.talk, Loc.read("res://data/talk.json"))
	if game.hud:
		game.hud.speak()
	for window in game.windows:
		window.refresh()


## The language of the button that was pressed.
static func choose_language(game: Game, name: String) -> void:
	language = name
	save_file()
	speak(game)
