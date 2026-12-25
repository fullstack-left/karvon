#!/bin/sh
# Hamma sinov: qoidalar, bozor balansi, hikoya, cho'l relyefi va hujjatlar.
#   scripts/test.sh [godot]      (godot topilmasa, yo'lini ber)
# Godot'dagi har qanday xato yozuvi ham sinovni yiqitadi.
cd "$(dirname "$0")/.." || exit 1
godot="${1:-godot}"
bad=0
export LANG=uz_UZ.UTF-8 # birinchi ochilishda o'yin qurilma tilini tanlaydi
out=$(mktemp) # its own file: two copies of the repository may be tested at once
trap 'rm -f "$out"' EXIT
"$godot" --headless --path game --import >/dev/null 2>&1
for t in rules bots growth story first plays ground ride tez wild sky journey caravan traffic guide places scenes jang talon qala qorgon suho birga vositachi taxta prologue windows til whole speed; do
	echo "== $t"
	"$godot" --headless --path game -s "tests/$t.gd" >"$out" 2>&1 || bad=1
	grep -v '^Godot Engine\|^$' "$out" | head -40
	if grep -q 'ERROR' "$out"; then bad=1; fi
done
echo "== hujjatlar"
python3 -I scripts/hujjat.py || bad=1
python3 -I scripts/yer.py --tekshir || bad=1
python3 -I scripts/gaplar.py || bad=1
python3 -I scripts/til.py || bad=1
python3 -I scripts/tekshir.py || bad=1
[ $bad = 0 ] && echo "HAMMASI JOYIDA" || echo "XATO BOR"
exit $bad
