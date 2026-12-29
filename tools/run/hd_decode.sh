#!/bin/bash
# hd_decode.sh <0.2.0 kit zip> [pack:minutes ..., default "small:5 full:5"]: is a slow moment with HD textures on the decoding of pictures while the game draws? soak.py for 5 minutes with
# the pack of the whole disc, then 5 minutes with a pack of the first level only (under the preload cap: nothing is decoded while playing).
# OVERLAY=<an engine runtime/ folder>: its files over the installed kit's, then a rebuild (to try an engine change before a kit).
# Results in logs/hd-decode: one line a second (*-samples.txt), the half-minute lines (*-soak.txt), the pack's lines of the game. Alone on a machine.
H="$(cd "$(dirname "$0")/../.." && pwd)"; source tools/run/env.sh
L="$W/logs/hd-decode"; rm -rf "$L" work/pack-full work/pack-small; mkdir -p "$L"
A="$HOME/RecompWorker/_shared/realesrgan-ncnn-vulkan-20220424"
rm -rf work/kit-try020; tools/run/kit_try.sh "$1" work/kit-try020 || exit 1; K="$(cat logs/kittry.dir)"
if [ -n "${OVERLAY:-}" ]; then
  rsync -r --checksum --exclude .git "$OVERLAY/" "$K/../psxrecomp/runtime/"      # no -t: ninja must see them as new
  ( cd "$K/.." && "$PY" psxrecomp/psxrecomp_cli.py rebuild --config game.toml --build-dir build-release --exe-basename Tomb_Raider_III --project-root . ) > "$L/overlay-rebuild.log" 2>&1 || { tail -20 "$L/overlay-rebuild.log"; exit 1; }
  echo "rebuilt with $OVERLAY: $(grep -c composition_kept "$K/Tomb_Raider_III") (1 = the new counters are in the program)"
fi
PACKS="${2:-small:5 full:5}"
case " $PACKS" in *" full:"*) "$PY" "$H/tools/assets/tr3_hdpack.py" ISO/*.cue --out "$W/work/pack-full" --ai "$A" > "$L/pack-full.txt" 2>&1 || { tail -20 "$L/pack-full.txt"; exit 1; };; esac
TR3_HD_LEVELS="DATA/JUNGLE.PSX DATA/TITLE.PSX CUTS/J.PSX" "$PY" "$H/tools/assets/tr3_hdpack.py" ISO/*.cue --out "$W/work/pack-small" --ai "$A" > "$L/pack-small.txt" 2>&1 || { tail -20 "$L/pack-small.txt"; exit 1; }
grep "HD pictures" "$L"/pack-*.txt
printf 'format_version = 2\n\n[[package]]\nid = "psx.enhancement.hd-textures"\nversion = "1.0.0"\n\n[[feature]]\npackage_id = "psx.enhancement.hd-textures"\nid = "hd-textures"\nenabled = true\n' > "$K/mods/state.toml"
P="$K/mods/texture-packs/SLUS-00691"; mkdir -p "$K/mods/texture-packs"; sleep 60
for p in $PACKS; do n="${p%:*}"; m="${p#*:}"
  rm -rf "$P"; mv "work/pack-$n" "$P"
  echo "== $n pack, $m minutes"
  SAMPLES="$L/$n-samples.txt" SOUND=real PLAYER_VIDEO=1 tools/run/run.sh "$K" tools/run/soak.py "$m" > "$L/$n-soak.txt" 2>&1; echo "soak exit $?"
  grep -E "texture pack" logs/game.log | head -3 | tee "$L/$n-pack-lines.txt" | cut -c1-200
  grep -E "VBlanks|FAILED|PLAYED" "$L/$n-soak.txt"
  rm -rf "$P"
done
rm -f "$K/mods/state.toml"; rm -rf work/kit-try020
echo "HD DECODE DONE"
