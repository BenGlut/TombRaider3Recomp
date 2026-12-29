#!/bin/bash
# hd_decode.sh <0.2.0 kit zip>: is a slow moment with HD textures on the decoding of pictures while the game draws? soak.py for 5 minutes with
# the pack of the whole disc, then 5 minutes with a pack of the first level only (under the preload cap: nothing is decoded while playing).
# Results in logs/hd-decode: one line a second (*-samples.txt), the half-minute lines (*-soak.txt), the pack's lines of the game. Alone on a machine.
H="$(cd "$(dirname "$0")/../.." && pwd)"; source tools/run/env.sh
L="$W/logs/hd-decode"; rm -rf "$L" work/pack-full work/pack-small; mkdir -p "$L"
A="$HOME/RecompWorker/_shared/realesrgan-ncnn-vulkan-20220424"
rm -rf work/kit-try020; tools/run/kit_try.sh "$1" work/kit-try020 || exit 1; K="$(cat logs/kittry.dir)"
"$PY" "$H/tools/assets/tr3_hdpack.py" ISO/*.cue --out "$W/work/pack-full" --ai "$A" > "$L/pack-full.txt" 2>&1 || { tail -20 "$L/pack-full.txt"; exit 1; }
TR3_HD_LEVELS="DATA/JUNGLE.PSX DATA/TITLE.PSX CUTS/J.PSX" "$PY" "$H/tools/assets/tr3_hdpack.py" ISO/*.cue --out "$W/work/pack-small" --ai "$A" > "$L/pack-small.txt" 2>&1 || { tail -20 "$L/pack-small.txt"; exit 1; }
grep "HD pictures" "$L"/pack-*.txt
printf 'format_version = 2\n\n[[package]]\nid = "psx.enhancement.hd-textures"\nversion = "1.0.0"\n\n[[feature]]\npackage_id = "psx.enhancement.hd-textures"\nid = "hd-textures"\nenabled = true\n' > "$K/mods/state.toml"
P="$K/mods/texture-packs/SLUS-00691"; mkdir -p "$K/mods/texture-packs"; sleep 60
for n in full small; do
  rm -rf "$P"; mv "work/pack-$n" "$P"
  echo "== $n pack"
  SAMPLES="$L/$n-samples.txt" SOUND=real PLAYER_VIDEO=1 tools/run/run.sh "$K" tools/run/soak.py 5 > "$L/$n-soak.txt" 2>&1; echo "soak exit $?"
  grep -E "texture pack" logs/game.log | head -3 | tee "$L/$n-pack-lines.txt" | cut -c1-200
  grep -E "VBlanks|FAILED" "$L/$n-soak.txt"
  rm -rf "$P"
done
rm -f "$K/mods/state.toml"; rm -rf work/kit-try020
echo "HD DECODE DONE"
