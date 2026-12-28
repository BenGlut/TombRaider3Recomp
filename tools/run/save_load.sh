#!/bin/bash
# save_load.sh: save in the first level, restart the game, load the save. Pictures in logs/shots-save and logs/shots.
source "$(dirname "$0")/env.sh"
rm -rf logs/shots-save
[ -d saves-test ] && mv saves-test "logs/saves-before-$(date +%Y%m%d-%H%M%S)"   # a card is set aside, never deleted
tools/run/run.sh "${DIR:-build-release}" tools/run/route_save.py; a=$?; mv logs/shots logs/shots-save; cp logs/game.log logs/game-save.log
[ $a = 0 ] || exit $a
tools/run/run.sh "${DIR:-build-release}" tools/run/route_load.py
