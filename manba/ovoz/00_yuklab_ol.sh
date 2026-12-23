#!/bin/bash
# Manba yozuvlarini GitHub'dan aniq commit bo'yicha yuklab oladi (~300 MB). Keyin: 01_tovushlar.py, 02_muhit.py, 03_musiqa.py
# Talab: git, curl, ffmpeg (libvorbis, libopus), python3 + numpy, scipy, matplotlib
set -e; D=${OVOZ_DL:-/tmp/ovoz_dl}; R=https://raw.githubusercontent.com
ol(){ mkdir -p "$D/$1"; curl -fsSL -m 120 -o "$D/$1/$2" "$3"; }
B=$R/boidbit/isl-vds/892caf9af666c1e1a343a6f7bdb9ad53c37c09e6/public/sfx/real
for f in camel-bell grain-pour sand-thud cloth coins water-pour wood-knock paper latch door-creak crowd-murmur donkey fire-crackle; do ol f_isl $f.mp3 $B/$f.mp3; done
B=$R/mwqwf/mutafail-factory/46635343d086fef60e3ed6532012847aa5bea1ba/assets/sfx
for f in footsteps_2 camels_1 camels_2 leather_1 leather_2 sworddraw_2 battle_2 wind_1 wind_2 fire_3; do ol f_mutafail $f.ogg $B/$f.ogg; done
B=$R/funcoder/omarchy-ambient/2686c861bff26bc7da55dd8e4e858f6d66d39a41/sounds
for f in wind crickets stream; do ol f_omarchy $f.ogg $B/$f.ogg; done
B=$R/adsouza/time-fly/81502e7c253d53134727adeabc2ff74f5f399dca/crates/timefly/assets/sounds/ambient
for f in street_diafarabe street_tunis; do ol f_timefly $f.ogg $B/$f.ogg; done
B=$R/novincode/atomcut-library/05e318144f9c28716de617f64b4d7b4f66562ad3/packs
for t in sand stone; do for s in l1 l2 l3 r1 r2 r3; do ol f_oga fantozzi-$t-$s.m4a $B/opengameart-fantozzis-footsteps-grasssand-stone/audio/fantozzi-$t-$s.m4a; done; done
ol f_oga sword-clash-3.m4a $B/opengameart-20-sword-sound-effects-attacks-and-clashes/audio/sword-clash-3.m4a
ol f_owl drink-sip-and-swallow.opus "$R/EternityForest/Free-SFX/73c6ab9fb2b6afb2b4c02f89c3c5a31e6a399c8f/Owlish/Sound%20Effects%20Pack/Human/drink-sip-and-swallow.opus"
B=$R/lavenderdotpet/CC0-Public-Domain-Sounds/f2b6264f9ab89fabc266914c3654685d68c5a39b
for f in "Page Turn 1" "Page Turn 2" "Page Turn 3" "Page Turn Fast" "Hardcover Tap 1" "Softcover Tap 1" "Pen Writing 1" "Fine Felt Writing 1"; do ol f_lav "${f// /_}.wav" "$B/bb%20-%20Books,%20Paper,%20Writing%20(Jan%202021)/${f// /%20}.wav"; done
for f in item_coins_01 item_coins_03; do ol f_lav rd_$f.ogg $B/80-CC0-RPG-SFX/$f.ogg; done
for f in handleCoins handleSmallLeather; do ol f_lav k_$f.ogg $B/kenney_rpgaudio/Audio/$f.ogg; done
repo(){ # repo(papka, manzil, commit, kerakli yo'llar...)
  local p=$D/$1/repo u=$2 c=$3; shift 3; [ -d "$p/.git" ] || git clone -q --filter=blob:none --no-checkout "$u" "$p"; git -C "$p" sparse-checkout set --no-cone "$@"; git -C "$p" checkout -q "$c"; }
repo facebookincubator_Meta-open-sound https://github.com/facebookincubator/Meta-open-sound a35af6ccc89efbb119778d41d12db03ecafb3889 /LICENSE /corpora/oculus-audio-pack/LICENSE '/systems/instruments/meta-nylon-guitar/ogg/INSGuitarNylon_String[GD]_Vel0[12]*' '/corpora/oculus-audio-pack/ogg/FEETHmn_ShoeDirt*' '/corpora/oculus-audio-pack/ogg/CLOTHMvmt_MovementWithGear*' '/corpora/oculus-audio-pack/ogg/WEAPSwrd*' '/corpora/oculus-audio-pack/ogg/WOODImpt_LargeWoodDrop*'
V='/Idiophones/Struck Idiophones'; M='/Membranophones/Struck Membranophones'
repo sgossner_VCSL https://github.com/sgossner/VCSL c1ea7bcc3c7309650ab0da9d15c9cd1fbc4a4c7e /LICENSE "$V/Hand Bells, Nepalese/" "$V/Cowbells/" "$V/Anvil/" "$V/Tambourine 1/" "$M/Frame Drum/" "$M/Darbuka/" '/Aerophones/Edge-blown Aerophones/Baroque Tenor Recorder/SusVib/'
repo sfzinstruments_aliexpress-erhu https://github.com/sfzinstruments/aliexpress-erhu 6615047b2fd06126877483e97b8bb4af9d00b080 /LICENSE /Samples/sus/
repo sfzinstruments_cithara-barbarica https://github.com/sfzinstruments/cithara-barbarica a47c10dc4a26538a8a56d31d3436488138292ca2 /LICENSE /Samples/nail/
echo "tayyor: $D"
