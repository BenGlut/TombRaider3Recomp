#!/bin/bash
# gate.sh: the thirty minutes of a release. The kit installed as a new player in work/kit-try (kit_try.sh makes it when it is not there), a new
# player's settings, the computer's sound device at volume 0, soak.py for SOAK_MINUTES (30). Nothing else must run on the machine.
source "$(dirname "$0")/env.sh"
[ -x work/kit-try/build-release/Tomb_Raider_III ] || tools/run/kit_try.sh work/kits/TombRaider3Recomp-0.1.0-macos-arm64.zip work/kit-try || exit 1
SOUND=real PLAYER_VIDEO=1 tools/run/run.sh "$W/work/kit-try/build-release" tools/run/soak.py "${SOAK_MINUTES:-30}"
