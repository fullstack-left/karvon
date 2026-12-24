extends SceneTree
## How much the game costs, measured in the same places every time: draw calls,
## triangles and memory (with a window), script time and hitches (without one).
##   godot --headless --fixed-fps 60 --path game -s tools/tezlik.gd -- 1
##   xvfb-run godot --fixed-fps 60 --rendering-driver opengl3 --rendering-method gl_compatibility --path game -s tools/tezlik.gd -- 1 /tmp/rasm
## The number is the level of Quality; a folder after it gets a picture of every
## place. 3D: draw calls of the land with its shadows, oyna: of the windows;
## uchbur, soyada: triangles in the picture and in the shadow map; teri: bodies
## with bones. Milliseconds: scripts in one frame (median, 99%, worst), the whole
## frame, and the work of all processor threads for it. With a window on a server
## that draws by processor the last one shows how heavy the shaders are: compare
## it before and after a change, it is not the time a phone needs.
## Set XDG_DATA_HOME to another folder to keep your own save.

const HEAD := "%-10s %6s %5s %8s %8s %6s %5s | %7s %7s %7s | %7s %7s"
const LINE := "%-10s %6d %5d %8d %8d %6d %5d | %7.2f %7.2f %7.2f | %7.2f %7d"
const SETTLE := 60 # frames until everybody has come and the meshes are chosen
const TIMED := 240

## name: [where, metres along the road, hour, camels, riding?]
const ROADS := {
	"yol": ["shoh_yoli", "samarqand", 2300.0, 30.0, 6, true],
	"qum": ["qizilqum", "buxoro", 1500.0, 30.0, 6, true],
	"sohil": ["daryo_yoli", "buxoro", 3500.0, 40.0, 6, true],
	"karvon12": ["shoh_yoli", "samarqand", 2300.0, 60.0, 12, true],
	"yolovchi": ["shoh_yoli", "samarqand", 2300.0, 60.0, 6, true],
}
const PLAYS := ["devor", "yulduz", "iz", "oq_ot"]


## Runs before (or after) everybody else in the frame.
class Mark:
	extends Node
	var at := 0

	func _init(first: bool) -> void:
		process_priority = -100000 if first else 100000

	func _process(_delta: float) -> void:
		at = Time.get_ticks_usec()


var game: Game
var first := Mark.new(true)
var last := Mark.new(false)
var seen := true # is anything drawn?
var folder := ""
var worst := {} # place -> [milliseconds, frame]


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	seen = DisplayServer.get_name() != "headless"
	folder = args[1] if args.size() > 1 and seen else ""
	Engine.max_fps = 0
	root.size = Vector2i(1280, 640)
	Save.erase()
	Options.load_file()
	Options.quality = int(args[0]) if not args.is_empty() else 0
	Options.eased = 0
	Options.fps = false
	seed(1)
	root.add_child(first)
	root.add_child(last)
	await _loading()
	print("%s, daraja %d, %d x %d" % [RenderingServer.get_current_rendering_method() if seen else "ekransiz", Quality.level, root.size.x, root.size.y])
	print(HEAD % ["joy", "3D", "oyna", "uchbur", "soyada", "tugun", "teri", "skript", "p99", "eng", "kadr", "mehnat"])
	await _all()
	if seen:
		print("video %d MB: rasm %d, to'r %d" % [_mega(Performance.RENDER_VIDEO_MEM_USED), _mega(Performance.RENDER_TEXTURE_MEM_USED), _mega(Performance.RENDER_BUFFER_MEM_USED)])
	Save.erase()
	game.free()
	await create_timer(0.4).timeout
	quit()


## From the start to the menu, and what took longest on the way.
func _loading() -> void:
	var start := Time.get_ticks_usec()
	game = (load("res://scenes/main.tscn") as PackedScene).instantiate()
	root.add_child(game)
	var made := Time.get_ticks_usec()
	var slow := 0.0
	while game.windows.is_empty():
		await process_frame
		slow = maxf(slow, (last.at - first.at) / 1000.0)
	print("yuklanish: %d ms, shundan dunyo %d ms, eng uzun qadam %d ms" % [(Time.get_ticks_usec() - start) / 1000, (made - start) / 1000, slow])


func _all() -> void:
	await _measure("menyu")
	game.new_game(7)
	await process_frame
	_quiet()
	var k := game.k
	k.flags.region = 3
	k.flags.xolmat = true
	k.flags.bahrom = true
	k.guards = 2
	for town: String in ["samarqand", "buxoro"]:
		k.state = Karvon.State.TOWN
		k.city = town
		game._stand_in_square()
		game.town()
		await _measure(town)
		_quiet()
	for id: String in ROADS:
		await _on_the_road(id)
	await _scenes()
	await _plays()


func _on_the_road(id: String) -> void:
	var spec: Array = ROADS[id]
	var k := game.k
	var line := Land.path(k.world.map, spec[0], spec[1])
	var at := Land.point(line, spec[2])
	k.state = Karvon.State.TOWN
	k.city = spec[1]
	k.camels = spec[4]
	game.ride_out(spec[0])
	k.calm_until = 1 << 20
	game.world.put(at, (Land.point(line, spec[2] + 30.0) - at).angle())
	game.world.clock.time = spec[3]
	game.trip.resume(at)
	game.trip.asked = true # no evening in the middle of a measurement
	game.hud.start(spec[0])
	game.touch.pilot = func() -> Vector2:
		var near := Land.nearest(line, game.world.rider.place)
		return (Land.point(line, near.along + 14.0) - game.world.rider.place).normalized() * 0.56
	if id == "yolovchi": # a small caravan comes the other way
		var others := game.world.traffic
		others._order = ["karvon"]
		others._come()
		if not others.now.is_empty():
			others.now.along = Land.nearest(others.line, at).along + 20.0
	await _measure(id)
	_quiet()


## The heaviest pictures: five robbers with their horses, blades, a fire at night.
func _scenes() -> void:
	var stage := game.world.stage
	game.held = true
	game.busy = true
	stage.block(5, "qaroqchi")
	await _measure("qaroqchi")
	stage.charge(3)
	await _measure("jang")
	stage.clear()
	game.world.clock.time = 95.0
	stage.camp(game.crew())
	await _measure("gulxan")
	stage.clear()
	game.world.settle_home(3)
	game.world.put(game.world.home.at(-1.5, -4.6), -PI / 2.0)
	game.world.clock.time = 60.0
	stage.watch_home("uy_3")
	await _measure("saroy")
	stage.clear()
	game.held = false
	game.busy = false


## The quests that are played, as Play.run opens them.
func _plays() -> void:
	game.held = true
	game.busy = true
	for id: String in PLAYS:
		game.world.timeless = true
		var play := Play.make(game, id)
		game.open(play)
		play.begin()
		await _measure(id)
		play.leave()
		_quiet()
		game.riding_play = false
		game.world.timeless = false
		game.world.show_hour(-1.0)
		game.stand_on_road(Vector2(900, 0), 0.0)
	game.held = false
	game.busy = false


func _quiet() -> void:
	game._drop_windows()
	game._forget_jobs()
	game.world.stage.clear()


func _measure(place: String) -> void:
	seed(place.hash())
	if game.world.terrain.scatter.has_method("done"): # every bush in its place, however slow this computer is
		while not game.world.terrain.scatter.done(game.world.rider.place):
			game.world.terrain.scatter.follow(game.world.rider.place)
	RenderingServer.render_loop_enabled = false # only the last pictures are needed, and a server draws slowly
	for i in SETTLE:
		await process_frame
	RenderingServer.render_loop_enabled = true
	var script := PackedFloat32Array()
	var frame := PackedFloat32Array()
	await process_frame
	var spent := _spent()
	var before := Time.get_ticks_usec()
	for i in (4 if seen else TIMED):
		await process_frame
		var now := Time.get_ticks_usec()
		script.append((last.at - first.at) / 1000.0)
		frame.append((now - before) / 1000.0)
		before = now
	spent = (_spent() - spent) / script.size()
	var skins := game.world.find_children("*", "MeshInstance3D", true, false).filter(func(m: MeshInstance3D) -> bool:
		return m.skin != null and m.is_visible_in_tree()).size()
	script.sort()
	frame.sort()
	const LAND := RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE
	const SHADE := RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW
	const CALLS := RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME
	const FACES := RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME
	print(LINE % [place, _count(LAND, CALLS) + _count(SHADE, CALLS), # Compatibility counts both as the first
			_count(RenderingServer.VIEWPORT_RENDER_INFO_TYPE_CANVAS, CALLS), _count(LAND, FACES), _count(SHADE, FACES),
			Performance.get_monitor(Performance.OBJECT_NODE_COUNT), skins,
			script[script.size() / 2], script[int(script.size() * 0.99)], script[-1], frame[frame.size() / 2], spent])
	if folder != "":
		DirAccess.make_dir_recursive_absolute(folder)
		root.get_texture().get_image().save_png("%s/%s_%d.png" % [folder, place, Quality.level])
	seed(1) # the next place is set up the same way every time


## Milliseconds all threads of this process have worked (Linux only).
func _spent() -> int:
	var file := FileAccess.open("/proc/self/stat", FileAccess.READ)
	var parts := file.get_line().get_slice(") ", 1).split(" ") if file else PackedStringArray()
	return (int(parts[11]) + int(parts[12])) * 10 if parts.size() > 12 else 0 # in hundredths of a second


func _count(kind: RenderingServer.ViewportRenderInfoType, what: RenderingServer.ViewportRenderInfo) -> int:
	return RenderingServer.viewport_get_render_info(root.get_viewport_rid(), kind, what)


func _mega(what: Performance.Monitor) -> float:
	return Performance.get_monitor(what) / 1048576.0
