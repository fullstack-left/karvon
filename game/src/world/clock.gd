class_name Clock
extends RefCounted
## Time of day and where the sun, the moon and the stars stand. No pictures:
## the sky asks it, and so will the rules. One day is 120 seconds, 80 of light
## and 40 of night (docs/DUNYO.md). The sky is the real one over Buxoro.

signal dawn(day: int)
signal dusk(day: int)

const DAY := 120.0
const LIGHT := 80.0
const LATITUDE := deg_to_rad(39.8)
const SPRING := deg_to_rad(25.0) # the sun's place among the stars, mid-April
const SUN_NORTH := deg_to_rad(9.0) # and how far north of the equator
const MONTH := 29.5

var day := 1
var time := 12.0 # seconds since dawn


func step(delta: float) -> void:
	var before := time
	time += delta
	if before < LIGHT and time >= LIGHT:
		dusk.emit(day)
	if time >= DAY:
		time -= DAY
		day += 1
		dawn.emit(day)


## Hour angle of the sun: 0 at noon, -PI/2 about dawn. The short night runs faster.
func hour() -> float:
	var half := _half_day()
	if time < LIGHT:
		return lerpf(-half, half, time / LIGHT)
	return lerpf(half, TAU - half, (time - LIGHT) / (DAY - LIGHT))


func sun() -> Vector3:
	return _sky(hour(), SUN_NORTH)


## 0 new, 0.5 full, 1 new again. The journey starts five days before full moon.
func moon_age() -> float:
	return fposmod((day + 9.0 + time / DAY) / MONTH, 1.0)


func moon() -> Vector3:
	return _sky(hour() - moon_age() * TAU, SUN_NORTH * cos(moon_age() * TAU))


func moon_light() -> float:
	return 0.5 - 0.5 * cos(moon_age() * TAU)


## Turns a star of data/stars.json into the 3D world (x east, y up, -z north).
func stars() -> Basis:
	var here := Basis(Vector3(0, cos(LATITUDE), sin(LATITUDE)), Vector3.RIGHT, Vector3(0, sin(LATITUDE), -cos(LATITUDE)))
	return here * Basis(Vector3.BACK, -(hour() + SPRING))


## 1 in the dark, 0 by day.
func night() -> float:
	return 1.0 - smoothstep(-0.22, -0.02, sun().y)


static func _sky(hour_angle: float, north: float) -> Vector3:
	var a := cos(north) * cos(hour_angle)
	return Vector3(-cos(north) * sin(hour_angle), a * cos(LATITUDE) + sin(north) * sin(LATITUDE),
			a * sin(LATITUDE) - sin(north) * cos(LATITUDE))


static func _half_day() -> float:
	return acos(-tan(LATITUDE) * tan(SUN_NORTH))
