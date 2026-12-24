extends SceneTree
## Does money stay worth having? A bot that builds goes on for hundreds of days:
## when does it reach each title, and does the next one always lie ahead?
##   godot --headless --path game -s tests/growth.gd

const GAMES := 12
const DAYS := 420

var world := Karvon.load_world()
var failed := false


func _init() -> void:
	var names: Array = world.mulk.titles
	var due := [[], [10, 40], [40, 95], [100, 210], [230, 410]] # days: about a minute of play each
	var reached := []
	var rich := []
	for i in names.size():
		reached.append([])
	for g in GAMES:
		var k := Karvon.new(world, g + 1)
		var bot := Bot.new(k, "aqlli", g)
		var seen := 0
		var marks := []
		while k.day < DAYS:
			bot.sell_all()
			bot.invest()
			while seen < k.title:
				seen += 1
				reached[seen].append(k.day)
			while marks.size() < int(k.day / 60.0):
				marks.append(Ledger.worth(k))
			if not bot.set_off(Road.options(k)):
				k.work()
				continue
			bot.travel()
		rich.append(marks)
	for i in range(1, names.size()):
		reached[i].sort()
		print("%-16s %2d / %d o'yin, %s-kun" % [names[i].name, reached[i].size(), GAMES, reached[i][reached[i].size() / 2] if not reached[i].is_empty() else "-"])
		_expect(reached[i].size() >= GAMES * 0.8, names[i].name + ": yetib bo'lmaydi")
		if not reached[i].is_empty():
			var day: int = reached[i][reached[i].size() / 2]
			_expect(day >= due[i][0] and day <= due[i][1], "%s: %d-kun, kerak %s" % [names[i].name, day, due[i]])
	var line := []
	for m in 6:
		var all := rich.map(func(r: Array) -> int: return r[m] if r.size() > m else 0)
		all.sort()
		line.append("%d-kun: %s" % [(m + 1) * 60, Loc.number(all[all.size() / 2])])
	print("boylik  ", ", ".join(line))
	print("NATIJA: ", "XATO BOR" if failed else "hammasi joyida")
	quit(1 if failed else 0)


func _expect(ok: bool, text: String) -> void:
	if not ok:
		failed = true
		print("XATO: ", text)
