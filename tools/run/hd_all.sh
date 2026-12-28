#!/bin/bash
# hd_all.sh: the HD pack of every level of the disc, both passes, in work/hdpack-all; its time and size. No game is started.
H="$(cd "$(dirname "$0")/../.." && pwd)"; source tools/run/env.sh
P=work/hdpack-all; A="$HOME/RecompWorker/_shared/realesrgan-ncnn-vulkan-20220424"; rm -rf $P; mkdir -p $P; S=$SECONDS
/usr/bin/time -l "$PY" "$H/tools/assets/tr3_hdpack.py" ISO/*.cue --out $P --ai "$A" > logs/hdpack-all.txt 2>&1 || { tail -20 logs/hdpack-all.txt; exit 1; }
{ echo "made in $((SECONDS - S)) s, $(du -sm $P | cut -f1) MB, $(ls $P/replacements | wc -l | tr -d ' ') pictures"; grep -E "HD pictures|maximum resident|real " logs/hdpack-all.txt; } | tee logs/hdpack-all-sum.txt
