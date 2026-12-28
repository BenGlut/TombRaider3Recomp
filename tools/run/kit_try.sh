#!/bin/bash
# kit_try.sh <kit zip> <new folder>: the kit as a new player gets it (macOS). Unpack it into an empty folder, run the two commands the setup
# window runs (generate, rebuild) with this computer's disc image, then play: the first level, then a save, a restart and a load. No file of
# this checkout goes into the folder. The setup window itself is not driven. Heavy.
set -eo pipefail
source "$(dirname "$0")/env.sh"; Z="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; [ -f "$Z" ] && [ -n "$2" ] || { sed -n 2,4p "$0"; exit 2; }
[ -e "$2" ] && { echo "$2 exists"; exit 1; }; mkdir -p "$2"; T="$(cd "$2" && pwd)"; ditto -x -k "$Z" "$T"
[ "$(ls "$T" | wc -l)" -eq 1 ] && [ -d "$T"/* ] && T="$(cd "$T"/* && pwd)"      # a kit with one top folder
CUE="$W/$(ls ISO/*.cue | head -1)"; S=$SECONDS
cli() { ( cd "$T" && "$PY" psxrecomp/psxrecomp_cli.py "$@" --project-root . ); }
cli generate --config game.toml --disc "$CUE" > logs/kittry-generate.log 2>&1 || { tail -20 logs/kittry-generate.log; exit 1; }
cli rebuild --config game.toml --build-dir build-release --exe-basename Tomb_Raider_III > logs/kittry-rebuild.log 2>&1 || { tail -20 logs/kittry-rebuild.log; exit 1; }
[ -x "$T/build-release/Tomb_Raider_III" ] || { echo "no program"; ls "$T/build-release" | head; exit 1; }
[ -x "$T/build-release/overlay_toolchain/python/bin/python3" ] && echo "overlay toolchain: present" || echo "overlay toolchain: MISSING (C67)"
grep -m3 -E "static overlay|Verified [0-9]+ images" logs/kittry-generate.log || true
echo "set up from the kit in $((SECONDS - S)) s, $(du -sh "$T" | cut -f1)"
echo "$T/build-release" > logs/kittry.dir
