class_name Sound
extends Node
## Everything one hears: the land (wind, night, storm, river), the caravan
## (steps, bells), the town, the windows and the music. Files: assets/ovoz,
## sources and credits: manba/ovoz/HISOBOT.md.

const FOLDER := "res://assets/ovoz/"
const SILENT := -60.0
const STRIDE := 1.5 # metres between two footfalls of a pacing camel
const REST := 70.0 # seconds of quiet after a piece of music on the road

static var _me: Sound

var game: Game
var _loops := {} # name -> AudioStreamPlayer
var _wanted := {} # name -> volume 0..1
var _voices: Array[AudioStreamPlayer] = []
var _bells: AudioStreamPlayer3D
var _music: AudioStreamPlayer
var _piece := ""
var _quiet := 0.0
var _gone := 0.0
var _foot := 0
var _last := Vector2.INF
var _heard := Vector2.INF # where the ear was when it last looked for the river
var _river := INF # metres to it
var _files := {}


func _init(owner_game: Game) -> void:
	game = owner_game
	_me = self
	process_mode = Node.PROCESS_MODE_ALWAYS
	for bus: String in ["Sado", "Musiqa"]:
		if AudioServer.get_bus_index(bus) < 0:
			AudioServer.add_bus()
			AudioServer.set_bus_name(AudioServer.bus_count - 1, bus)
	for name: String in ["shamol_kun_sikl", "tun_sikl", "boron_sikl", "daryo_sikl", "bozor_sikl", "olov_sikl"]:
		var p := AudioStreamPlayer.new()
		p.stream = _file("muhit/" + name, true)
		p.bus = "Sado"
		p.volume_db = SILENT
		_loops[name] = p
		add_child(p)
	for i in 8:
		var v := AudioStreamPlayer.new()
		v.bus = "Sado"
		_voices.append(v)
		add_child(v)
	_music = AudioStreamPlayer.new()
	_music.bus = "Musiqa"
	_music.finished.connect(func() -> void: _quiet = REST)
	add_child(_music)
	_bells = AudioStreamPlayer3D.new()
	_bells.stream = _file("muhit/karvon_qongiroqlari_sikl", true)
	_bells.bus = "Sado"
	_bells.unit_size = 9.0
	_bells.max_distance = 90.0


func _ready() -> void:
	game.world.add_child(_bells)
	set_levels()


## The small sounds of the road and the music, read before the first step: a
## file that is read in the middle of the ride stops the picture for a moment.
func warm() -> void:
	for pair: Array in [["qadam_yer", 6], ["qadam_qum", 6], ["qongiroq_orta", 2], ["yuk_gijir", 4], ["tuya_ovoz", 4]]:
		for i: int in pair[1]:
			_file("tovush/" + pair[0] + "_%d" % (i + 1), false)
	for piece: String in ["yol", "tun", "bozor"]:
		_file("musiqa/" + piece, false)


func _exit_tree() -> void:
	if _me == self:
		_me = null


## A short sound of a window or of the hand: Sound.play("interfeys/ui_tanga").
static func play(what: String, volume := 1.0, pitch := 1.0) -> void:
	if _me:
		_me._play(what, volume, pitch)


## One of several takes: Sound.any("tovush/tanga", 4).
static func any(what: String, takes: int, volume := 1.0, spread := 0.06) -> void:
	play("%s_%d" % [what, randi_range(1, takes)], volume, randf_range(1.0 - spread, 1.0 + spread))


func set_levels() -> void:
	for pair: Array in [["Sado", Options.sound], ["Musiqa", Options.music]]:
		var bus := AudioServer.get_bus_index(pair[0])
		AudioServer.set_bus_volume_db(bus, linear_to_db(maxf(pair[1], 0.001)))
		AudioServer.set_bus_mute(bus, pair[1] <= 0.01)


func _process(delta: float) -> void:
	delta /= Engine.time_scale
	_land()
	for name: String in _loops:
		var p: AudioStreamPlayer = _loops[name]
		var to: float = _wanted.get(name, 0.0)
		var now := db_to_linear(p.volume_db)
		now = move_toward(now, to, delta * 0.7)
		p.volume_db = linear_to_db(maxf(now, 0.001))
		if now > 0.004 and not p.playing:
			p.play(randf() * 4.0)
		elif now <= 0.004 and p.playing:
			p.stop()
	_steps(delta)
	_tune(delta)


func _land() -> void:
	var w := game.world
	var out := game.k == null or game.k.state != Karvon.State.TOWN
	var night := w.hour.night()
	var storm := w.heaven.storm
	_wanted.shamol_kun_sikl = (0.75 * (1.0 - night) + 0.2) * (1.0 - storm) if out else 0.12
	_wanted.tun_sikl = 0.8 * night * (1.0 - storm) if out else 0.0
	_wanted.boron_sikl = storm if out else 0.0
	_wanted.bozor_sikl = 0.0 if out else 0.55
	_wanted.olov_sikl = 0.7 if game.at_fire or w.stage.burning() else 0.0
	if w.rider.place.distance_squared_to(_heard) > 9.0:
		_heard = w.rider.place
		_river = INF
		for id: String in game.data.map.rivers:
			_river = minf(_river, Land.nearest(game.data.map.rivers[id], _heard).far)
	_wanted.daryo_sikl = 0.8 * (1.0 - smoothstep(25.0, 150.0, _river)) if out else 0.0


## The rhythm of the road: soft feet, and every other step the bell of Oqbosh.
func _steps(_delta: float) -> void:
	var w := game.world
	var moving := w.riding and w.rider.speed > 0.4
	_bells.volume_db = linear_to_db(clampf(w.rider.speed / Rider.WALK, 0.001, 1.0) * 0.8) if moving and not w.caravan.camels.is_empty() else SILENT
	if moving and not _bells.playing:
		_bells.play(randf() * 5.0)
	elif not moving and _bells.playing:
		_bells.stop()
	if not w.caravan.camels.is_empty():
		_bells.position = w.caravan.camels[mini(2, w.caravan.camels.size() - 1)].position + Vector3.UP
	if not moving or _last == Vector2.INF:
		_last = w.rider.place
		return
	_gone += _last.distance_to(w.rider.place)
	_last = w.rider.place
	if _gone < STRIDE * (1.0 if not game.fast else 2.0):
		return
	_gone = 0.0
	_foot += 1
	any("tovush/qadam_yer" if w.ground.mark(w.rider.place).r > 0.35 else "tovush/qadam_qum", 6, 0.45)
	if _foot % 2 == 0:
		_play("tovush/qongiroq_orta_%d" % randi_range(1, 2), randf_range(0.16, 0.30), randf_range(0.97, 1.03))
	if _foot % 14 == 0:
		any("tovush/yuk_gijir", 4, 0.25)
	if _foot % 90 == 41:
		any("tovush/tuya_ovoz", 4, 0.4)


## Menu and night: the ney. Town: the bazaar tune. Road: one piece, then the
## wind alone for a while.
func _tune(delta: float) -> void:
	var piece := "tun"
	if game.k != null:
		piece = "bozor" if game.k.state == Karvon.State.TOWN else ("tun" if game.world.clock.night() > 0.5 else "yol")
	if piece != _piece:
		if _music.playing:
			_music.volume_db -= delta * 24.0
			if _music.volume_db > -40.0:
				return
			_music.stop()
		_piece = piece
		_quiet = 2.0
	_quiet -= delta
	if not _music.playing and _quiet <= 0.0:
		_music.stream = _file("musiqa/" + piece, false)
		_music.volume_db = -5.0 if piece == "bozor" else 0.0
		_music.play()


func _play(what: String, volume: float, pitch: float) -> void:
	for v in _voices:
		if not v.playing:
			v.stream = _file(what, false)
			v.volume_db = linear_to_db(maxf(volume, 0.001))
			v.pitch_scale = pitch
			v.play()
			return


func _file(name: String, loop: bool) -> AudioStream:
	if not _files.has(name):
		var stream: AudioStreamOggVorbis = load(FOLDER + name + ".ogg")
		stream.loop = loop
		_files[name] = stream
	return _files[name]
