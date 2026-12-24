#!/bin/sh
# Xarita yoki joylar o'zgarganda hamma tayyor faylni qayta yasaydi:
#   scripts/dunyo.sh /yo'l/godot
cd "$(dirname "$0")/.." || exit 1
python3 scripts/yer.py && python3 manba/tabiat/relyef.py | tail -1 \
	&& "$1" --headless --path game --import >/dev/null 2>&1; "$1" --headless --path game -s tools/joylar.gd 2>&1 | tail -1
