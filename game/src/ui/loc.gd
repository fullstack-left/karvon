class_name Loc
extends RefCounted
## Words of the interface: data/ui.json. Loc.t("bozor.olish", {"n": 15}).
## Texts are typed with a plain apostrophe; the screen gets the real letters.

static var _words: Dictionary = {}
static var language := "uz"


static func t(key: String, with: Dictionary = {}) -> String:
	if _words.is_empty():
		_words = JSON.parse_string(FileAccess.get_file_as_string("res://data/ui.json"))
	var text: String = _words[language].get(key, _words.uz.get(key, ""))
	if text == "":
		push_error("matn yo'q: " + key)
		return key
	for what: String in with:
		text = text.replace("{" + what + "}", str(with[what]))
	return letters(text)


## o' and g' become oʻ and gʻ, every other apostrophe the soft one.
static func letters(text: String) -> String:
	for pair: Array in [["o'", "oʻ"], ["O'", "Oʻ"], ["g'", "gʻ"], ["G'", "Gʻ"], ["'", "ʼ"]]:
		text = text.replace(pair[0], pair[1])
	return text


## 14800 -> "14 800"
static func number(n: int) -> String:
	var digits := str(absi(n))
	var out := ""
	while digits.length() > 3:
		out = " " + digits.right(3) + out
		digits = digits.left(-3)
	return ("−" if n < 0 else "") + digits + out


static func signed(n: int) -> String:
	return ("+" if n > 0 else "") + number(n)
