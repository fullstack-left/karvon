extends SceneTree
# import qilingan GLB'da tayanch tuyog' tezligi va balandligi: 30 Hz (kalit kadrlar) va 120 Hz (oraliq kadrlar bilan).
# Tayanch oynasi (kadr): har oyoq yerga tekkan va uzilgan kalit kadr
const OYNA := {"yurish": {"orqatuyoq_L": [0,18], "oldtuyoq_L": [8,25], "orqatuyoq_R": [15,33], "oldtuyoq_R": [23,40]}, "yelish": {"orqatuyoq_L": [0,8], "oldtuyoq_R": [0,8], "orqatuyoq_R": [10,18], "oldtuyoq_L": [10,18]},
 "chopish": {"orqatuyoq_L": [0,4], "orqatuyoq_R": [2,6], "oldtuyoq_L": [5,8], "oldtuyoq_R": [8,11]}, "turish": {"orqatuyoq_R": [0,180], "oldtuyoq_L": [0,180], "oldtuyoq_R": [0,180]}, "hurkish": {"orqatuyoq_L": [0,51], "orqatuyoq_R": [0,51], "oldtuyoq_L": [0,51]}}
func _init(): run()
func run():
	await process_frame
	var t = load("res://m/ot.glb").instantiate(); root.add_child(t); var ap: AnimationPlayer = t.find_child("AnimationPlayer", true, false); var sk: Skeleton3D = t.find_children("*", "Skeleton3D", true, false)[0]
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var uch = {"oldtuyoq_L": Vector3(.133,0,.567), "oldtuyoq_R": Vector3(-.133,0,.567), "orqatuyoq_L": Vector3(.130,0,-.560), "orqatuyoq_R": Vector3(-.130,0,-.560)}
	for a in ap.get_animation_list(): print(a, " uzunligi ", snapped(ap.get_animation(a).length, .001), " takror ", ap.get_animation(a).loop_mode)
	for c in [["turish",0.0],["yurish",1.7],["yelish",3.8],["chopish",10.0],["hurkish",0.0]]:
		for hz in [30, 120]:
			var a = ap.get_animation(c[0]); var worst = 0.0; var side = 0.0; var hi = 0.0; var cnt = 0; var lo = 9.0; var sag = 0.0
			for n in OYNA[c[0]]:
				var w = OYNA[c[0]][n]; var prev = null; var first = null; var k = hz / 30
				for i in range(w[0] * k, w[1] * k + 1):
					var s = i / float(hz); var tm = fposmod(s, a.length) if c[1] > 0 else minf(s, a.length); ap.play(c[0]); ap.seek(clampf(tm, 0, a.length - .00001), true); ap.advance(0)
					var b = sk.find_bone(n); var p = sk.get_bone_global_pose(b) * (sk.get_bone_global_rest(b).affine_inverse() * uch[n]); p.z += c[1] * s; hi = maxf(hi, p.y); lo = minf(lo, p.y)
					if first == null: first = p
					if prev != null: worst = maxf(worst, abs(p.z - prev.z) * hz); side = maxf(side, abs(p.x - prev.x) * hz); sag = maxf(sag, abs(p.z - first.z)); cnt += 1
					prev = p
			print(c[0], " ", hz, " Hz: ", cnt, " oraliq, sirpanish sm/s ", snapped(worst * 100, .01), " yonga ", snapped(side * 100, .01), ", joyidan eng ko'p siljish mm ", snapped(sag * 1000, .1), ", uch balandligi mm ", snapped(lo * 1000, .1), "..", snapped(hi * 1000, .1))
	t.free(); quit()
