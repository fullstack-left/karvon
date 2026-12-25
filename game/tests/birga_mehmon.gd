extends SceneTree
## A guest for tests/birga.gd, in a process of its own:
##   godot --headless --path game -s tests/birga_mehmon.gd -- name port token [seconds until it falls out]
## Writes what it has seen to user://mehmon_<name>.json.

var game: Game
var log_ := {"started": [], "ended": [], "why": "", "men": 0, "moved": 0.0, "gap": 0.0, "waves": 0, "packs": [], "rank": 0, "hits": 0, "apart": 0.0}
var name_ := ""
var falls := INF
var _time := 0.0
var _from := Vector2.INF
var _hp := -1.0
var _apart := 0.0 # how long he has been far from where the host sees him


func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	name_ = a[0]
	if a.size() > 3:
		falls = float(a[3])
	root.size = Vector2i(1280, 720)
	game = load("res://scenes/main.tscn").instantiate()
	root.add_child(game)
	await process_frame
	var screen := PartyScreen.new(game)
	game.open(screen)
	var p := Party.now
	p.name_ = name_
	p.token = int(a[2])
	p.changed.connect(func() -> void:
		if not p.room.is_empty() and not p.room.playing and not p.player(p.me).is_empty() and not p.player(p.me).ready:
			p.ready_(true))
	p.started.connect(func() -> void:
		_from = Vector2.INF
		log_.started.append(p._spec.mode))
	p.ended.connect(func(r: Dictionary) -> void: log_.ended.append(r))
	p.closed_.connect(func(why: String) -> void:
		log_.why = why
		_write()
		quit())
	screen._joining = p.join("127.0.0.1", int(a[1]))


func _process(delta: float) -> bool:
	_time += delta
	if _time > falls: # as if the telephone had died
		_write()
		OS.kill(OS.get_process_id())
	if Party.now == null or Party.now.game_ == null:
		return false
	var g: Node = Party.now.game_
	if g is Arena:
		var a: Arena = g
		log_.men = maxi(log_.men, a.ours.size() + a.theirs.size())
		log_.waves = maxi(log_.waves, a.wave)
		log_.packs = a.packs.duplicate()
		if a.hero.hp < _hp:
			log_.hits += 1
		_hp = a.hero.hp
		_lead(a)
		if a.echo.seen.has(a.hero.number):
			log_.gap = maxf(log_.gap, a.hero.place.distance_to(a.echo.seen[a.hero.number].place)) if _time > 1.0 else 0.0
			_apart = _apart + delta if a.hero.place.distance_to(a.echo.seen[a.hero.number].place) > 2.5 else 0.0
			log_.apart = maxf(log_.apart, _apart)
			if _from == Vector2.INF:
				_from = a.hero.place
			log_.moved = maxf(log_.moved, a.hero.place.distance_to(_from))
	elif g is Race and g.clock > 0.0:
		var r: Race = g
		var to: Vector2 = r.spec.gates[mini(r.runners[r.my].gate + 1, r.last())]
		game.touch.release()
		game.world.rider.steer = (to - game.world.rider.place).normalized()
		log_.rank = r.rank(r.my)
	return false


## A robber goes for a camel and away with the bale, a guard for the nearest man.
func _lead(a: Arena) -> void:
	var h := a.hero
	a.captain.shield = false
	if h.enemy and h.laden:
		a.captain.stick = (h.place - a.middle).normalized()
		return
	var near: Fighter
	for f in a.against(h):
		if f.alive() and (near == null or f.far(h) < near.far(h)):
			near = f
	var goal := near.place if near else a.middle
	if h.enemy:
		for i in a.packs.size():
			if a.packs[i] == 0:
				goal = a.camel_at(i)
				break
	var gap := goal - h.place
	a.captain.stick = gap.normalized() if gap.length() > 1.5 else Vector2.ZERO
	if near and near.far(h) < 2.6 and randf() < 0.08:
		a.captain.strike()


func _write() -> void:
	FileAccess.open("user://mehmon_%s.json" % name_, FileAccess.WRITE).store_string(JSON.stringify(log_))
