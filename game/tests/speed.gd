extends SceneTree
## A phone has 16 to 33 milliseconds for a picture. Here is watched that no
## change eats them unseen: how long the scripts work in a frame, how much
## stands in the tree, and that nothing is drawn behind a window that hides all.
## The limits are three to five times what was measured (docs/DUNYO.md), so a
## slow or busy computer does not fail. Exact numbers: tools/tezlik.gd.
##   godot --headless --path game -s tests/speed.gd

const FRAMES := 90
const SCRIPT := {"shahar": 2.0, "yol": 2.5, "jang": 3.0} # milliseconds, the better half of the frames
const NODES := {"shahar": 1300, "yol": 1200, "jang": 1400}

var bad := 0
var game: Game


## Runs before (or after) everybody else in the frame.
class Mark:
	extends Node
	var at := 0

	func _init(first: bool) -> void:
		process_priority = -100000 if first else 100000

	func _process(_delta: float) -> void:
		at = Time.get_ticks_usec()


var first := Mark.new(true)
var last := Mark.new(false)


func _initialize() -> void:
	var kept := FileAccess.get_file_as_bytes(Save.FILE) if Save.exists() else PackedByteArray()
	Save.erase()
	Options.load_file()
	Options.quality = 0
	root.add_child(first)
	game = load("res://scenes/main.tscn").instantiate()
	root.add_child(game)
	root.add_child(last)
	await process_frame
	game.new_game(7)
	_quiet()
	await _covered()
	_planted()
	await _town()
	await _road()
	await _fight()
	_unseen()
	Save.erase()
	if not kept.is_empty():
		FileAccess.open(Save.FILE, FileAccess.WRITE).store_buffer(kept)
	print("NATIJA: hammasi joyida" if bad == 0 else "XATO: %d ta" % bad)
	game.free()
	await create_timer(0.4).timeout
	quit(mini(bad, 1))


func _check(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		print("XATO: ", what)


func _quiet() -> void:
	game._drop_windows()
	game._forget_jobs()
	game.world.stage.clear()


func _measure(what: String) -> void:
	for i in 40:
		await process_frame
	var spent := PackedInt32Array()
	for i in FRAMES:
		await process_frame
		spent.append(last.at - first.at)
	spent.sort()
	var ms := spent[FRAMES / 4] / 1000.0
	var nodes := int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))
	print("  %-7s skript %.2f ms (chegara %.1f), %d tugun (chegara %d)" % [what, ms, SCRIPT[what], nodes, NODES[what]])
	_check(ms < SCRIPT[what], "%s: skriptlar kadrda %.2f ms oladi" % [what, ms])
	_check(nodes < NODES[what], "%s: sahnada %d tugun" % [what, nodes])


func _town() -> void:
	game.k.city = "samarqand"
	game._stand_in_square()
	game.town()
	await _measure("shahar")
	_quiet()


func _road() -> void:
	game.k.camels = 12
	game.k.guards = 2
	game.ride_out("shoh_yoli")
	game.touch.pilot = func() -> Vector2: return Vector2.from_angle(game.world.rider.heading) * 0.56
	await _measure("yol")
	_check(game.world.rider.speed > 1.0, "o'lchov paytida karvon yurmadi")


func _fight() -> void:
	game.held = true
	game.busy = true
	game.world.stage.block(5, "qaroqchi")
	game.world.stage.charge(3)
	await _measure("jang")
	game.world.stage.clear()
	game.held = false
	game.busy = false


## Behind a window that hides everything the land is not drawn; behind one that
## people talk in front of it, it is; and nothing stays switched off.
func _covered() -> void:
	_check(not root.disable_3d, "oynasiz ham yer chizilmayapti")
	game.town()
	_check(not root.disable_3d, "shahar oynasi ortida maydon chizilmayapti")
	var market := game.open(MarketScreen.new(game))
	_check(root.disable_3d, "bozor oynasi ortida yer behuda chizilyapti")
	market.refresh()
	_check(root.disable_3d, "oyna yangilangach, yer yana chizilyapti")
	game.later(func() -> void: await game.ask("", [{"who": "", "text": "a"}]))
	await process_frame
	_check(not root.disable_3d, "suhbat paytida yer ko'rinmayapti")
	(game.windows[-1] as TalkScreen)._next()
	await process_frame
	await process_frame
	_check(root.disable_3d, "suhbatdan keyin bozor ortida yer chizilyapti")
	game.close(market)
	await process_frame
	_check(not root.disable_3d, "bozor yopildi, yer qaytmadi")
	game.open(MapScreen.new(game))
	_check(root.disable_3d, "xarita ortida yer behuda chizilyapti")
	_quiet()
	await process_frame
	await process_frame
	_check(not root.disable_3d, "xarita yopildi, yer qaytmadi")


## After a jump the bushes are planted a few in each frame. On a slow phone that
## must come to an end as well, and then cost nothing.
func _planted() -> void:
	var scatter := game.world.terrain.scatter
	var usual := Scatter.budget
	Scatter.budget = 5 # a very slow phone: one row, and the time is over
	var frames := 0
	for place: Vector2 in [Vector2(-900, 900), Vector2(1200, -150)]:
		for i in 1000:
			scatter.follow(place)
			frames += 1
			if scatter.done(place):
				break
		_check(scatter.done(place), "sekin telefonda butalar hech qachon ekib bo'linmaydi: %s" % place)
	Scatter.budget = usual
	print("  butalar: sekin telefonda %d kadrda ekildi" % (frames / 2))


## The camera knows what is before it and what is not.
func _unseen() -> void:
	var rig := game.world.rig
	rig.camera.transform = Transform3D(Basis.IDENTITY, Vector3.ZERO) # looks to -z
	rig.note()
	_check(CameraRig.sees(Vector3(0, 0, -20)), "ro'paradagi ko'rinmaydi deyildi")
	_check(CameraRig.sees(Vector3(1.0, 0, 1.0)), "yonginasidagi ko'rinmaydi deyildi")
	_check(not CameraRig.sees(Vector3(0, 0, 9)), "orqadagi ko'rinadi deyildi")
	_check(not CameraRig.sees(Vector3(60, 0, -10)), "chetdagi ko'rinadi deyildi")
