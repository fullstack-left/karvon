class_name Quality
extends RefCounted
## One game for a simple phone and for a desktop: everything that costs
## drawing time asks here how much it may spend.
##   0 light: a simple phone, 30 frames
##   1 good:  a strong phone or a browser on a computer
##   2 high:  a computer with a video card (Forward+)

const NAMES := ["yengil", "orta", "yuqori"]
const TABLE := {
	# what: [light, good, high]
	"shadow_size": [0, 2048, 4096], # 0: soft patches under everybody instead
	"shadow_far": [0.0, 45.0, 160.0], # metres
	"shadow_parts": [1, 2, 4],
	# Compatibility on Android leaks some 100 KB in every frame when MSAA meets anything that
	# draws through the inner buffer: glow, colour adjustments, a 3D scale (godot#126228).
	# So levels 0 and 1 may have MSAA or those, never both; tests/quality.gd watches it.
	"msaa": [Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_4X],
	"detail": [0.0, 1.0, 1.0], # relief on sand, stone and cloth (normal maps)
	"glow": [false, false, true],
	"air": [false, false, true], # beams of light in the dust, contact shade, indirect light
	"plants": [1.0, 2.0, 5.0], # how many times more grass and bushes
	"sight": [1.0, 1.0, 1.6], # how much farther the land is drawn
	"fine": [1.0, 1.2, 3.0], # how much farther the fine meshes are used
	"unseen": [0.25, 0.034, 0.034], # seconds between two movements of those behind the camera; their shadow may be seen
	"rich": [false, false, true], # the models with twice the detail (_hd)
}

static var level := guess()


## What this device can carry, if the player has not chosen himself.
static func guess() -> int:
	if DisplayServer.get_name() == "headless":
		return 0 # tests
	if RenderingServer.get_current_rendering_method() == "forward_plus":
		return 2
	if OS.has_feature("web"):
		return 0 if OS.has_feature("web_android") or OS.has_feature("web_ios") else 1
	if OS.has_feature("mobile"):
		var card := RenderingServer.get_video_adapter_name().to_lower()
		var number := int(card.get_slice("adreno", 1).to_int()) if "adreno" in card else 0
		# Adreno 640 and up, 710 and up; Mali with G7x and many cores tells nothing sure
		return 1 if number >= 640 and number != 642 and OS.get_memory_info().get("physical", 0) > 5.0e9 else 0
	return 1


## Before the world is made: the player's own choice, or what fits the device.
static func choose(own: int) -> void:
	level = own if own >= 0 else guess()


static func apply(screen: Viewport) -> void:
	screen.msaa_3d = of("msaa")
	screen.use_debanding = level > 0


## Do bodies near the camera throw a real shadow?
static func cast() -> GeometryInstance3D.ShadowCastingSetting:
	return GeometryInstance3D.SHADOW_CASTING_SETTING_ON if of("shadow_size") > 0 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


static func of(what: String) -> Variant:
	return TABLE[what][level]
