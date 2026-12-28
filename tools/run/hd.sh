#!/bin/bash
# hd.sh [level files]: make the HD pack (DualPass, both passes) for the levels given (default: the Jungle) in the build folder, switch the
# engine's texture packs on, and compare two pictures with and without it (hd_compare.py). Run from the project folder on a mini:
#   work/v020/tools/run/hd.sh
H="$(cd "$(dirname "$0")/../.." && pwd)"; source tools/run/env.sh
P=build-release/mods/texture-packs/SLUS-00691; A="$HOME/RecompWorker/_shared/realesrgan-ncnn-vulkan-20220424"
rm -rf "$P"; mkdir -p "$P"
TR3_HD_LEVELS="${*:-DATA/JUNGLE.PSX}" "$PY" "$H/tools/assets/tr3_hdpack.py" ISO/*.cue --out "$P" --ai "$A" > logs/hdpack.txt 2>&1 || { tail -20 logs/hdpack.txt; exit 1; }
tail -6 logs/hdpack.txt; du -sh "$P"; echo "pictures in the pack: $(ls "$P/replacements" | wc -l)"
printf 'format_version = 2\n\n[[package]]\nid = "psx.enhancement.hd-textures"\nversion = "1.0.0"\n\n[[feature]]\npackage_id = "psx.enhancement.hd-textures"\nid = "hd-textures"\nenabled = true\n' > build-release/mods/state.toml
IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-release "$H/tools/run/hd_compare.py"; rc=$?
rm -f build-release/mods/state.toml
ls "$P/dumps" 2>/dev/null > logs/hd-dumps.txt; ls "$P/replacements" > logs/hd-names.txt; rm -rf "$P/dumps"        # the dumps are game art
cp logs/game.log logs/game-hd.log
exit $rc
