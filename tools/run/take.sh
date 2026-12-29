#!/bin/bash
# take.sh <kit zip> <take folder> search | <route.json>: the film of a release on one machine: the kit installed as a new player in work/kit-film-<version>,
# its HD pack made by the kit's own tool, take.py, then sound.py on a build of the same kit folder that keeps the sound. Heavy.
H="$(cd "$(dirname "$0")/../.." && pwd)"; source tools/run/env.sh
Z="$1"; O="$2"; R="$3"; V="$(cat VERSION)"; D="work/kit-film-$V"; L="${RUN_OUT:-$W/logs}"
if [ ! -s "$D.dir" ] || [ ! -x "$(cat "$D.dir" 2>/dev/null)/Tomb_Raider_III" ]; then
  rm -rf "$D"; tools/run/kit_try.sh "$Z" "$D" || exit 1; cp logs/kittry.dir "$D.dir"
fi
K="$(cat "$D.dir")"; P="$K/mods/texture-packs/SLUS-00691-dualpass"
if [ ! -f "$P/made.txt" ]; then
  mkdir -p "$P"
  "$PY" "$K/../tools/assets/tr3_hdpack.py" ISO/*.cue --out "$P" --ai "$HOME/RecompWorker/_shared/realesrgan-ncnn-vulkan-20220424" > "$L/pack.txt" 2>&1 || { tail -20 "$L/pack.txt"; exit 1; }
  grep "HD pictures" "$L/pack.txt"
fi
printf 'format_version = 2\n\n[[package]]\nid = "tr3.hd-textures"\nversion = "1.0.0"\n\n[[feature]]\npackage_id = "tr3.hd-textures"\nid = "hd-textures"\nenabled = true\n' > "$K/mods/state.toml"
IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh "$K" tools/run/take.py "$O" "$R" || exit 1
[ "$R" = search ] && exit 0
grep -h "texture pack" logs/game.log | head -3
M="$K/../build-measure"
( cd "$K/.." && "$PY" psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-measure --exe-basename Tomb_Raider_III \
    --no-pgo --no-toolchain-download --cmake-extra=-DPSX_DEBUG_TOOLS=ON ) > "$L/build-measure.log" 2>&1 || { tail -20 "$L/build-measure.log"; exit 1; }
mkdir -p "$M/mods"; cp "$K/mods/state.toml" "$M/mods/"; mkdir -p "$M/mods/texture-packs"; [ -e "$M/mods/texture-packs/SLUS-00691-dualpass" ] || ln -s "$P" "$M/mods/texture-packs/SLUS-00691-dualpass"
tools/run/run.sh "$M" tools/run/sound.py "$O" || exit 1
cp "$O/take.txt" "$L/take.txt"; du -sh "$O" "$D"
