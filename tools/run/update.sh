#!/bin/bash
# update.sh <public version's kit.zip> <new kit.zip> <new folder>     rules C53 and C78, by the player's path. After the update.sh of the
# Tomb Raider V port.
#  1. the public kit set up from nothing through its launcher; a game saved on the card, a save state, the volume set to 80;
#  2. the new kit unzipped over it, the root program opened, "Generate & rebuild";
#  3. PLAY in the launcher: the save state, the card save, the volume; five minutes in the Jungle with the real sound device;
#  4. what is new: "HD Textures (from your disc)" turned on, the launcher makes the pack, five minutes with it.
# Window hidden, sound volume 0 for the counted minutes. Heavy: through shared/pool.py. The new folder goes under remote/.
source "$(dirname "$0")/env.sh"; OLD="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; NEW="$(cd "$(dirname "$2")" && pwd)/$(basename "$2")"; K="$3"
[ -f "$OLD" ] && [ -f "$NEW" ] && [ -n "$K" ] || { sed -n 2,7p "$0"; exit 2; }; [ -e "$K" ] && { echo "$K exists"; exit 2; }
CUE="$(ls "$W"/ISO/*.cue | head -1)"; EXE=Tomb_Raider_III; L="$W/logs/update"; rm -rf "$L"; mkdir -p "$L" logs/shots "$K"; K="$(cd "$K" && pwd)"
B="$K/build-release"; export SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy PSX_VSYNC=0
listening() { lsof -nP -iTCP:4478 -sTCP:LISTEN >/dev/null 2>&1; }
R=""; stop() { for p in $(lsof -t "$B/$EXE" "$K/$EXE" 2>/dev/null); do kill "$p"; done; [ -n "$R" ] && { kill $R 2>/dev/null; wait $R 2>/dev/null; }; R=""; local n=0; while listening && [ $n -lt 60 ]; do sleep 1; n=$((n + 1)); done; }
trap stop EXIT
# a player's login shell, not this script's: the setup and the rebuild find the tools as a player's computer gives them
player() { env -i PSX_VSYNC=0 SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy HOME="$HOME" USER="$USER" TERM=xterm TMPDIR="$TMPDIR" LNG_TEST_HIDDEN=1 PSX_HIDDEN_WINDOW=1 LNG_SCRIPT="$1" CUE="$CUE" EXE="$EXE" \
    zsh -lc 'export PATH="$HOME/.local/bin:/opt/homebrew/bin:$PATH"; exec ./$EXE --disc "$CUE"'; }
built() {                           # built <log>: wait until the game the launcher builds has opened
  for _ in $(seq 480); do sleep 5; grep -q "game config .*build-release" "$1" && return 0; kill -0 $R 2>/dev/null || break; done; return 1; }
open_game() {                       # open_game <name>: the built program, PLAY in its launcher
  listening && { echo "port 4478 is in use"; exit 1; }
  ( cd "$B" && PSX_HIDDEN_WINDOW=1 PSX_DEBUG_SERVER=1 PSX_X_INPUT_INJECT_FULL=1 LNG_TEST_HIDDEN=1 LNG_SCRIPT="wait:60;shot:$L/$1.png;play" \
      SDL_AUDIO_DRIVER="${AUDIO:-dummy}" SDL_AUDIODRIVER="${AUDIO:-dummy}" exec ./$EXE --debug-port 4478 --disc "$CUE" ) > "$L/$1.log" 2>&1 & R=$!
  for _ in $(seq 3600); do listening && return 0; kill -0 $R 2>/dev/null || break; sleep 0.5; done
  echo "FAILED: $1: the game did not start"; grep -v audiodiag "$L/$1.log" | tail -8 | cut -c1-250; exit 1
}
route() { local name="$1"; shift; SAVES="$K" "$PY" "$@" > "$L/route-$name.log" 2>&1; local c=$?; grep -E "VBlanks|FAILED|OK|cards|state|places|underruns|minutes," "$L/route-$name.log" | grep -v look | cut -c1-230 | tail -14; [ $c = 0 ] || exit $c; }
volume() {                          # volume <n> <settings.toml>
  "$PY" - "$2" "$1" <<'P'
import os, re, sys
p = sys.argv[1]; s = open(p).read() if os.path.exists(p) else ''
if not re.search(r'(?m)^\[audio\]', s): s += '\n[audio]\n'
body = re.search(r'(?ms)^\[audio\]\n(.*?)(?=^\[|\Z)', s); kept = ''.join(l for l in body[1].splitlines(True) if not l.startswith('volume'))
open(p, 'w').write(s[:body.start(1)] + 'volume = %s\n' % sys.argv[2] + kept + s[body.end(1):])
P
}
exe() { shasum -a 256 "$B/$EXE" | cut -c1-16; }

echo "== 1. the public version, set up from nothing"
unzip -q "$OLD" -d "$K" || exit 1; cd "$K" || exit 1; echo "zip $(shasum -a 256 "$OLD" | cut -c1-16), VERSION $(cat VERSION)"; T=$(date +%s)
player "wait:60;shot:$L/probe.png;quit" > "$L/probe.log" 2>&1
size="$("$PY" -c 'import struct,sys; print("%dx%d" % struct.unpack(">II", open(sys.argv[1],"rb").read()[16:24]))' "$L/probe.png")"; echo "window $size"
case "$size" in                               # Check tools, then Generate & rebuild
  1100x880) C1=323,548; C2=366,766 ;; 1016x812) C1=281,514; C2=324,766 ;;
  *) echo "FAILED: no click positions for a window of $size (see $L/probe.png)"; exit 1 ;;
esac
player "wait:120;shot:$L/setup1.png;click:$C1;wait:600;shot:$L/setup2.png;click:$C2;wait:600;shot:$L/setup3.png;wait:54000" > "$L/setup.log" 2>&1 & R=$!
built "$L/setup.log" || { echo "FAILED: the game's window did not open (see $L/setup*.png)"; grep -v audiodiag "$L/setup.log" | tail -8 | cut -c1-250; exit 1; }
sleep 10; stop; echo "set up in $(( $(date +%s) - T )) s"
cd "$W" || exit 1
open_game old; route save tools/run/route_save.py; route state-before tools/run/update.py before; stop
volume 80 "$B/settings.toml"; OLDEXE=$(exe); echo "version $(cat "$B/psx_game_version.txt"), program $OLDEXE, volume 80 set"
CARD="$(find "$K" -name 'card1.mc*' | head -1)"; [ -n "$CARD" ] || { echo "FAILED: no memory card"; exit 1; }; SUM=$(md5 -q "$CARD"); echo "card ${CARD#$K/}"

echo "== 2. the new kit unzipped over it, Generate & rebuild"
unzip -oq "$NEW" -d "$K" || exit 1; cd "$K" || exit 1; echo "zip $(shasum -a 256 "$NEW" | cut -c1-16), VERSION $(cat VERSION)"; T=$(date +%s)
player "wait:120;shot:$L/over-1.png;click:$C2;wait:600;shot:$L/over-2.png;wait:54000" > "$L/over.log" 2>&1 & R=$!
built "$L/over.log" || { echo "FAILED: the updated game did not open (see $L/over-*.png)"; grep -v audiodiag "$L/over.log" | tail -8 | cut -c1-250; exit 1; }
sleep 10; stop
grep -m1 "codegen_setup: This folder holds version" "$L/over.log" | cut -c1-200; grep -q "codegen_setup: This folder holds version" "$L/over.log" || { echo "FAILED: the setup window did not ask to update"; exit 1; }
NOWEXE=$(exe); echo "rebuilt in $(( $(date +%s) - T )) s: version $(cat "$B/psx_game_version.txt"), program $NOWEXE (old one $OLDEXE)"
[ "$NOWEXE" != "$OLDEXE" ] && [ "$(cat "$B/psx_game_version.txt")" = "$(cat "$K/VERSION")" ] || { echo "FAILED: still the old game"; exit 1; }
# the program itself, not only the version file: the HD mod and its tool's name came with 0.2.0
LC_ALL=C grep -aq 'tr3_hdpack.py' "$B/$EXE" && ls -d "$B"/mods/*/tr3.hd-textures >/dev/null 2>&1 && echo "the program and its mods are the new ones" || { echo "FAILED: the program is not the new one"; exit 1; }
cd "$W" || exit 1

echo "== 3. PLAY: the save state, the card, the volume, five minutes"
[ "$(md5 -q "$CARD")" = "$SUM" ] && echo "card unchanged by the update" || { echo "FAILED: the card changed"; exit 1; }
open_game state; route state-after tools/run/update.py after; stop
open_game card; route load tools/run/route_load.py; stop
grep -m1 '^volume' "$B/settings.toml"; grep -q '^volume = 80' "$B/settings.toml" || { echo "FAILED: the volume was lost"; exit 1; }
volume 0 "$B/settings.toml"
AUDIO=coreaudio open_game soak; route soak tools/run/soak.py 5; stop

echo "== 4. what is new: HD Textures on, the pack made by the launcher"
# Real-ESRGAN as an earlier run left it (the download itself is not tried here)
export XDG_CACHE_HOME="$K/cache-test"; mkdir -p "$XDG_CACHE_HOME/psxrecomp/imports/tr3-hd"
ditto "$HOME/RecompWorker/_shared/realesrgan-ncnn-vulkan-20220424" "$XDG_CACHE_HOME/psxrecomp/imports/tr3-hd/realesrgan-ncnn-vulkan-20220424"
printf 'format_version = 2\n\n[[package]]\nid = "tr3.hd-textures"\nversion = "1.0.0"\n\n[[feature]]\npackage_id = "tr3.hd-textures"\nid = "hd-textures"\nenabled = true\n' > "$B/mods/state.toml"
T=$(date +%s); AUDIO=coreaudio open_game hd; echo "launcher to game, the pack made on the way: $(( $(date +%s) - T )) s"
cat "$B/mods/texture-packs/SLUS-00691-dualpass/status.txt" 2>/dev/null | head -4; du -sm "$B/mods/texture-packs/SLUS-00691-dualpass" | cut -f1
route hd-soak tools/run/soak.py 5; stop
grep -E "texture pack" "$L/hd.log" | head -3 | cut -c1-230
rm -rf "$B/mods/texture-packs/SLUS-00691-dualpass"
echo "UPDATE TEST DONE"
