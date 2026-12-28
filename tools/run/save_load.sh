#!/bin/bash
# save_load.sh: save in the first level, restart the game, load the save. Pictures in logs/shots-save and logs/shots.
source "$(dirname "$0")/env.sh"
rm -rf saves-test logs/shots-save
tools/run/run.sh build-release tools/run/route_save.py; a=$?; mv logs/shots logs/shots-save; cp logs/game.log logs/game-save.log
[ $a = 0 ] || exit $a
tools/run/run.sh build-release tools/run/route_load.py
