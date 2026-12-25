#!/bin/sh
# Hamma sinov: qoidalar, bozor balansi, hikoya, cho'l relyefi va hujjatlar.
#   scripts/test.sh [godot] [sinov ...]      (godot topilmasa, yo'lini ber; sinov nomi yozilmasa, hammasi)
# Godot'dagi har qanday xato yozuvi ham sinovni yiqitadi.
cd "$(dirname "$0")/.." || exit 1
godot="${1:-godot}"
[ $# -gt 0 ] && shift
py=python3; "$py" -c "" 2>/dev/null || py=python # Windows'da nomi boshqa
bad=0
export LANG=uz_UZ.UTF-8 # birinchi ochilishda o'yin qurilma tilini tanlaydi
out=$(mktemp) # its own file: two copies of the repository may be tested at once
home=$(mktemp -d) # sinovlar saqlovni o'chiradi: o'yinchinikiga tegmasin (Linux va Windows)
export XDG_DATA_HOME="$home" APPDATA="$home"
trap 'rm -rf "$out" "$home"' EXIT
"$godot" --headless --path game --import >/dev/null 2>&1
all="rules bots growth story first plays ground ride tez wild sky journey caravan traffic guide places scenes jang talon qala qorgon suho birga vositachi taxta prologue windows til whole speed"
for t in ${*:-$all}; do
	echo "== $t"
	"$godot" --headless --path game -s "tests/$t.gd" >"$out" 2>&1 || bad=1
	grep -v '^Godot Engine\|^$' "$out" | head -40
	if grep -q 'ERROR' "$out"; then bad=1; fi
done
[ $# -gt 0 ] && { [ $bad = 0 ] && echo "JOYIDA" || echo "XATO BOR"; exit $bad; }
echo "== hujjatlar"
"$py" -I -X utf8 scripts/hujjat.py || bad=1
"$py" -I -X utf8 scripts/yer.py --tekshir || bad=1
"$py" -I -X utf8 scripts/gaplar.py || bad=1
"$py" -I -X utf8 scripts/til.py || bad=1
"$py" -I -X utf8 scripts/tekshir.py || bad=1
[ $bad = 0 ] && echo "HAMMASI JOYIDA" || echo "XATO BOR"
exit $bad
