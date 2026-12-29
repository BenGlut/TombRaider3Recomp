#!/bin/bash
# hd_speed.sh: speed and memory with the HD pack of every level: the 0.1.0 kit installed as a new player (work/kit-try), its pack, soak.py for
# SOAK_MINUTES (10) at normal speed (PACK=0: the same run without the pack, to compare) with a new player's settings and the sound device at volume 0. Nothing else must run on the machine.
H="$(cd "$(dirname "$0")/../.." && pwd)"; source tools/run/env.sh
[ -x work/kit-try/build-release/Tomb_Raider_III ] || tools/run/kit_try.sh work/kits/TombRaider3Recomp-0.1.0-macos-arm64.zip work/kit-try || exit 1
K="$W/work/kit-try/build-release"; P="$K/mods/texture-packs/SLUS-00691"; A="$HOME/RecompWorker/_shared/realesrgan-ncnn-vulkan-20220424"
rm -rf "$P"; rm -f "$K/mods/state.toml"
if [ "${PACK:-1}" = 1 ]; then
  mkdir -p "$P"
  "$PY" "$H/tools/assets/tr3_hdpack.py" ISO/*.cue --out "$P" --ai "$A" > logs/hdpack-speed.txt 2>&1 || { tail -20 logs/hdpack-speed.txt; exit 1; }
  grep "HD pictures" logs/hdpack-speed.txt; du -sm "$P" | cut -f1
  printf 'format_version = 2\n\n[[package]]\nid = "psx.enhancement.hd-textures"\nversion = "1.0.0"\n\n[[feature]]\npackage_id = "psx.enhancement.hd-textures"\nid = "hd-textures"\nenabled = true\n' > "$K/mods/state.toml"
  sleep 60                                   # the pack maker's work is over before the count starts
fi
SOUND=real PLAYER_VIDEO=1 tools/run/run.sh "$K" tools/run/soak.py "${SOAK_MINUTES:-10}"; rc=$?
grep -E "texture pack" logs/game.log | head -3
rm -f "$K/mods/state.toml"; rm -rf "$P"
exit $rc
