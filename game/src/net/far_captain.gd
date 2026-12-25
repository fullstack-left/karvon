class_name FarCaptain
extends Captain
## The guest's own hands: nothing is done here, it is only written down.

func strike() -> void:
	pressed[0] = (pressed[0] + 1) % 256


func shoot() -> void:
	pressed[1] = (pressed[1] + 1) % 256


func dodge() -> void:
	pressed[2] = (pressed[2] + 1) % 256


func take(whom: Fighter) -> void:
	super(whom)
	pressed = [0, 0, 0]


func written() -> PackedByteArray:
	var out := PackedByteArray([0, 0, 0, pressed[0], pressed[1], pressed[2]])
	out.encode_s8(0, roundi(stick.x * 100.0))
	out.encode_s8(1, roundi(stick.y * 100.0))
	out[2] = int(shield)
	return out
