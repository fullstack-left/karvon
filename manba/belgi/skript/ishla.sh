#!/bin/sh
# Hammasi: sh ishla.sh        Tanlab: sh ishla.sh ipak tuz
D=$(cd "$(dirname "$0")" && pwd)
[ $# -eq 0 ] && set -- $(/tmp/bv/bin/python -I "$D/ishla.py" --royxat | tail -1) && HAMMA=1
V=/tmp/belgi/varaq_sinov.png; [ -n "$HAMMA" ] && V="$D/../varaq.png"
/tmp/bv/bin/python -I "$D/ishla.py" "$@" 2>&1 | grep --line-buffered -E "^BELGI|XATO|Error|File \"/home|Traceback"
python3 -I "$D/post.py" post "$@" && python3 -I "$D/post.py" "$V" "$@"
