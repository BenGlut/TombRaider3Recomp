#!/bin/bash
# hd_film.sh: the film with the HD pack on (the Jungle's levels), recorded with the measure build like filmjob.sh. Run from the project folder:
#   work/v020/tools/run/hd_film.sh          results in work/film-hd-small, work/console-hd-small, work/film-hd/{take.txt,sound.wav}
H="$(cd "$(dirname "$0")/../.." && pwd)"; source tools/run/env.sh; rc=0
tools/run/build.sh measure > logs/build-measure-job.log 2>&1 || { tail -20 logs/build-measure-job.log; exit 1; }
P=build-measure/mods/texture-packs/SLUS-00691; A="$HOME/RecompWorker/_shared/realesrgan-ncnn-vulkan-20220424"
rm -rf "$P"; mkdir -p "$P"
TR3_HD_LEVELS="DATA/JUNGLE.PSX" "$PY" "$H/tools/assets/tr3_hdpack.py" ISO/*.cue --out "$P" --ai "$A" > logs/hdpack.txt 2>&1 || { tail -20 logs/hdpack.txt; exit 1; }
printf 'format_version = 2\n\n[[package]]\nid = "psx.enhancement.hd-textures"\nversion = "1.0.0"\n\n[[feature]]\npackage_id = "psx.enhancement.hd-textures"\nid = "hd-textures"\nenabled = true\n' > build-measure/mods/state.toml
rm -rf work/film-hd work/film-hd-small work/console-hd-small; mkdir -p work/film-hd-small work/console-hd-small
IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-measure "$H/tools/run/film.py" work/film-hd || rc=1
rm -f build-measure/mods/state.toml; rm -rf "$P/dumps"          # the dumps are game art
grep -c "replacements, 0 ambiguous" logs/game.log
for f in work/film-hd/frames/*.png; do sips -z 660 880 -s format jpeg -s formatOptions 85 "$f" --out "work/film-hd-small/$(basename "${f%.png}").jpg" >/dev/null; done
for f in work/film-hd/console/*.png; do sips -s format jpeg -s formatOptions 92 "$f" --out "work/console-hd-small/$(basename "${f%.png}").jpg" >/dev/null; done
exit $rc
