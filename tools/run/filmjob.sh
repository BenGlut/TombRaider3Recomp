#!/bin/bash
# filmjob.sh: the music level, the film and the large pictures, in one job. The film and the sound are recorded with the measure build (a
# player's build keeps no history of the sound); the pictures come from the player's build at four times the console's resolution.
source "$(dirname "$0")/env.sh"; rc=0
tools/run/build.sh measure > logs/build-measure-job.log 2>&1 || { tail -20 logs/build-measure-job.log; exit 1; }
[ -n "$FILM_ONLY" ] || tools/run/run.sh build-measure tools/run/music.py || rc=1
IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-measure tools/run/film.py work/film || rc=1
rm -rf work/stills work/stills-small work/film-small work/console-small; mkdir -p work/stills-small work/film-small work/console-small
if [ -z "$FILM_ONLY" ]; then
rm -rf saves-test; IR=4x tools/run/run.sh build-release tools/run/stills.py route_save.py || rc=1
IR=4x tools/run/run.sh build-release tools/run/stills.py route_end.py || rc=1
fi
for f in work/stills/*.png; do sips -z 960 1280 -s format jpeg -s formatOptions 88 "$f" --out "work/stills-small/$(basename "${f%.png}").jpg" >/dev/null; done
for f in work/film/frames/*.png; do sips -z 660 880 -s format jpeg -s formatOptions 85 "$f" --out "work/film-small/$(basename "${f%.png}").jpg" >/dev/null; done
for f in work/film/console/*.png; do sips -s format jpeg -s formatOptions 92 "$f" --out "work/console-small/$(basename "${f%.png}").jpg" >/dev/null; done
rm -rf work/stills
exit $rc
