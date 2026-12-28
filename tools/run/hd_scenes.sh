#!/bin/bash
# hd_scenes.sh: build the game, make the HD pack of the whole disc as the mod does at start, switch the mod on and count the replaced draws
# (hd_scenes.py). Run from the project folder on a mini: work/v020/tools/run/hd_scenes.sh
H="$(cd "$(dirname "$0")/../.." && pwd)"; source tools/run/env.sh
# The project folder holds another branch: lend it this worktree's build files and mod for the build, then give its own back.
cp CMakeLists.txt logs/CMakeLists.before; cp "$H/CMakeLists.txt" CMakeLists.txt; rm -rf logs/mods.before; cp -R mods logs/mods.before; cp -R "$H/mods/." mods/
back() { cp logs/CMakeLists.before CMakeLists.txt; rm -rf mods; cp -R logs/mods.before mods; }; trap back EXIT
tools/run/build.sh > logs/build-release-job.log 2>&1 || { tail -20 logs/build-release-job.log; exit 1; }
grep -c tr3_hd_textures logs/build-release.log || true
P=build-release/mods/texture-packs/SLUS-00691-dualpass; A="$HOME/RecompWorker/_shared/realesrgan-ncnn-vulkan-20220424"
rm -rf build-release/mods/texture-packs; mkdir -p "$P" logs/hd-scenes
/usr/bin/time -l "$PY" -I "$H/tools/assets/tr3_hdpack.py" ISO/*.cue --out "$P" --ai "$A" > logs/hd-scenes/pack.txt 2>&1 || { tail -20 logs/hd-scenes/pack.txt; exit 1; }
cp "$P/made.txt" logs/hd-scenes/ 2>/dev/null; du -sh "$P"
printf 'format_version = 2\n\n[[package]]\nid = "tr3.hd-textures"\nversion = "1.0.0"\n\n[[feature]]\npackage_id = "tr3.hd-textures"\nid = "hd-textures"\nenabled = true\n' > build-release/mods/state.toml
IR=4x tools/run/run.sh build-release "$H/tools/run/hd_scenes.py"; rc=$?
rm -f build-release/mods/state.toml
# What was drawn and is not in the pack: up to 300 of those pictures, to see what they are. Game art, never committed.
mkdir -p logs/hd-scenes/left; ( cd "$P/replacements" && find . -type f ) | sed 's#.*/##' | sort > logs/hd-scenes/names.txt
find "$P/dumps" -type f -name '*.png' 2>/dev/null | while read -r f; do grep -qxF "$(basename "$f")" logs/hd-scenes/names.txt || echo "$f"; done > logs/hd-scenes/left.txt
echo "drawn: $(find "$P/dumps" -type f -name '*.png' | wc -l), not in the pack: $(wc -l < logs/hd-scenes/left.txt)"
head -300 logs/hd-scenes/left.txt | while read -r f; do cp "$f" logs/hd-scenes/left/; done
rm -rf "$P/dumps"; cp logs/shots/*hd-*.png logs/hd-scenes/ 2>/dev/null; cp logs/hd-scenes.json logs/game.log logs/hd-scenes/
exit $rc
