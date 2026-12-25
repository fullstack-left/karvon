class_name World
extends Node3D
## The open land: ground, sky, storm, the caravan and the camera behind it.
## It moves only while `riding`; what the ride means is up to Journey.

const HOME := "rustam_saroyi" # the father's caravanserai, see settle_home
const HOME_TOWN := "samarqand"
const HOME_SEEN := 170.0
const BESIDE := 0.36 # in a town the camera turns this much, so the sight stands beside the window

var ground := Ground.load_file()
var terrain := Terrain.new(ground)
var clock := Clock.new()
var hour := clock # what the sky shows: the clock, or for a scene another hour
var heaven := Heaven.new(clock)
var storm := Storm.new()
var rider: Rider
var caravan: Caravan
var stage: Stage
var places: Places
var guide: Guide
var traffic: Traffic
var birds: Birds
var wild: Wild
var inns: Inns # built by the player
var forts: Forts # and his fort in the open land
var spots: Spots # what the errands lead to
var grown: Array[Scenery] = [] # what has been built in a town that rises with the player
var gaze := Vector2.INF # a scene far from the leader: the land is made ready there
var home: Scenery # the yard before the father's inn, as far as it is bought back
var _home_level := -1
var _shaded := Vector2.INF # where the leader stood when the patches were laid
var shadows := Shadows.new(ground)
var rig: CameraRig
var riding := false
var edge_storm := 0.0 # near the end of the open land
var timeless := false # a scene is played: one rides, but the day stands still
var still := false # the camera stands where a scene has put it
var town_view: Array = [] # and where it goes back to while the caravan is in a town


func _init(map: Dictionary) -> void:
	rider = Rider.new(ground, map.edge)
	rider.gallop = false
	rig = CameraRig.new(rider)
	caravan = Caravan.new(ground, rider.model)
	stage = Stage.new(self)
	places = Places.new(ground, map)
	guide = Guide.new(self)
	traffic = Traffic.new(self)
	birds = Birds.new(self)
	wild = Wild.new(self)
	inns = Inns.new(self)
	forts = Forts.new(self)
	spots = Spots.new(self)
	heaven.mirror = (terrain.water.mesh as PlaneMesh).material
	rider.solid = places.solid
	for node: Node in [heaven, terrain, storm, rider, caravan, rig, stage, places, guide, traffic, birds, wild, inns, forts, spots, shadows]:
		add_child(node)


## A fixed view for the menu and for scenes. `turn` is pitch and yaw.
func look(from: Vector3, turn: Vector2, angle: float) -> void:
	still = true
	rig.camera.position = from
	rig.camera.rotation = Vector3(turn.x, turn.y, 0)
	rig.camera.fov = angle


## Who lives and works before the father's caravanserai: 0 it is locked and
## guarded, 3 it is full of guests (data/sahna.json: "uy_0" to "uy_3").
func settle_home(level: int) -> void:
	if level == _home_level:
		return
	if home != null:
		home.queue_free()
	_home_level = level
	home = Scenery.new(self, places.map.places[HOME].pos + Vector2(0, 13), -PI / 2.0)
	add_child(home)
	home.fill(Scenery.book()["uy_%d" % level])


## The plot or the inn in this town, from in front of its gate and to the left
## of a window that stands on the right.
func look_at_inn(city: String, level: int) -> void:
	var spec: Dictionary
	var yard: Scenery
	if city == HOME_TOWN:
		settle_home(maxi(_home_level, 0))
		yard = home
		spec = Scenery.book()["uy_%d" % _home_level]
		inns.drop()
	else:
		inns.show_yard(city, level)
		yard = inns.yard
		spec = Scenery.book()["mulk_%d" % level]
	var eye: Array = spec.get("oyna", spec.kamera)
	var to: Array = spec.qarash
	gaze = yard.place
	terrain.follow(gaze)
	var from := ground.spot(yard.at(eye[0], eye[1])) + Vector3.UP * float(eye[2])
	var way := ground.spot(yard.at(to[0], to[1])) + Vector3.UP * float(to[2]) - from
	look(from, Vector2(atan2(way.y, Vector2(way.x, way.z).length()), atan2(-way.x, -way.z) - 0.27), 58.0)


## An event of the night is seen by night, whenever the rules have thrown it.
## Below zero: the sky goes by the clock again.
func show_hour(time: float) -> void:
	hour = clock
	if time >= 0.0:
		hour = Clock.new()
		hour.day = clock.day
		hour.time = time
	heaven.clock = hour


## Back behind the caravan.
func unlook() -> void:
	gaze = Vector2.INF
	if not town_view.is_empty():
		look(town_view[0], town_view[1], town_view[2])
		return
	still = false
	rig.camera.fov = 60.0
	rig.reset()


func put(place: Vector2, way: float) -> void:
	town_view = []
	gaze = Vector2.INF
	stage.clear()
	stage.empty_square()
	still = false
	rig.camera.fov = 60.0
	rider.put(place, way)
	caravan.gather(place, way)
	rig.reset()
	places.follow(place, true)
	_follow(0.0)


## Qo'qon is a ruin until the player builds there: every level of his inn brings
## houses and people of its own (data/sahna.json: "qoqon_1" ...).
func grow(town: String, level: int) -> void:
	for g in grown:
		g.queue_free()
	grown.clear()
	for i in range(1, level + 1):
		if Scenery.book().has("%s_%d" % [town, i]):
			var g := Scenery.new(self, places.map.places[town].pos, 0.0)
			add_child(g)
			g.fill(Scenery.book()["%s_%d" % [town, i]])
			grown.append(g)


## What the player has built and what his errands lead to.
func know(k: Karvon) -> void:
	inns.know(k)
	forts.know(k)
	spots.know(k)


## Into the square of a town: the caravan rests there, the bazaar is busy.
func enter(town: String) -> void:
	var plan := Plan.new(places.map, town, false)
	var stand: Array = plan.spec.stand
	put(plan.spot(stand[0], stand[1]), plan.way + deg_to_rad(stand[2]))
	var v: Array = plan.spec.view
	var from: Vector3 = ground.spot(plan.spot(v[0], v[1])) + Vector3.UP * v[2]
	var to: Vector3 = ground.spot(plan.spot(v[3], v[4])) + Vector3.UP * v[5] - from
	town_view = [from, Vector2(atan2(to.y, Vector2(to.x, to.z).length()), atan2(-to.x, -to.z) + BESIDE), v[6]]
	unlook()
	stage.fill_square(plan)


func _process(delta: float) -> void:
	if get_viewport().disable_3d: # a window covers everything, see Cover
		return
	if riding:
		if not timeless:
			clock.step(delta)
		rider.step(delta)
	if not still:
		rig.step(delta)
	rig.note()
	_follow(delta)
	var alone := stage.open or timeless
	guide.step(delta if riding and not timeless else 0.0001, not alone)
	traffic.step(delta if riding and not timeless else 0.0, not alone)
	birds.step(delta if riding and not timeless else 0.0, not alone)
	wild.step(delta if riding and not timeless else 0.0, not alone)
	if home != null:
		home.visible = rider.place.distance_to(home.place) < HOME_SEEN
		if home.visible:
			home.step(delta, rig.camera.position)
	inns.step(delta, rig.camera.position)
	forts.step(delta, rig.camera.position)
	spots.step(delta, rig.camera.position)
	for g in grown:
		g.step(delta, rig.camera.position)
	caravan.step(delta, rider.place, rider.speed if riding else 0.0, rig.camera.position)
	_shade()


func _follow(delta: float) -> void:
	terrain.follow(rider.place if gaze == Vector2.INF else gaze)
	terrain.shine(hour.sun())
	places.follow(rider.place if gaze == Vector2.INF else gaze)
	storm.step(delta if riding else 0.0, rig.camera.position, heaven.env.fog_light_color)
	heaven.storm = maxf(storm.strength, edge_storm)
	heaven.update(rig.camera.position)


func _shade() -> void:
	# On the square only a hand moves now and then, nobody walks
	if not riding and not stage.open and _shaded == rider.place and Engine.get_process_frames() % 8 != 0:
		return
	_shaded = rider.place
	var sun := hour.sun()
	shadows.begin()
	shadows.add(rider.place, rider.heading, Vector2(1.45, 0.62), 1.7, sun)
	for i in caravan.camels.size():
		var c := caravan.camels[i]
		if c.position.distance_squared_to(rig.camera.position) < 3600.0:
			shadows.add(caravan.places[i], c.rotation.y + PI / 2.0, Vector2(1.45, 0.62), 1.7, sun)
	if guide.visible:
		shadows.add(Vector2(guide.horse.position.x, -guide.horse.position.z), guide.horse.rotation.y + PI / 2.0, Vector2(1.2, 0.45), 1.5, sun)
	if traffic.visible:
		for a in traffic.animals:
			if a.position.distance_squared_to(rig.camera.position) < 1600.0:
				shadows.add(Vector2(a.position.x, -a.position.z), a.rotation.y + PI / 2.0, Vector2(1.2, 0.5), 1.5, sun)
	for a in wild.herd:
		if a.at.distance_squared_to(rider.place) < 3600.0:
			shadows.add(a.at, a.way, Vector2(0.62, 0.2), 0.7, sun)
	for p: Person in stage.cast.values() + stage.gang + stage.guards + stage.folk:
		if p.visible and stage.fire == null:
			shadows.add(Vector2(p.position.x, -p.position.z), p.rotation.y + PI / 2.0, Vector2(0.34, 0.3), 1.6, sun)
	# With a real shadow map the patches are only the darkness right under the feet
	var depth := 0.0 if heaven.light.shadow_enabled else 0.42
	shadows.finish(depth * smoothstep(-0.05, 0.12, sun.y) * (1.0 - heaven.storm) + 0.16)
