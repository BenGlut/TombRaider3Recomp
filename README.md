# Tomb Raider III Recompiled

Tomb Raider III for the PlayStation (USA (NTSC), disc SLUS-00691), translated to native code with
[psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp).

**In progress: there is no version to download yet.**

## What works

Proved on macOS (Apple silicon) with scripted play: the opening films, the title menu, a new game, the Jungle with sound, a save with a
Savegame Crystal, then the same save loaded after a restart.

Not tested: the end of a level, the other levels, Windows, Linux, the French disc (SLES-01682). Some menu pages are drawn as plain
colour gradients, not yet compared with the original. [NOTES.md](NOTES.md) has the figures.

## Your own disc

You need your own copy of the game. No code, picture or sound from the disc is stored here: the game is built on your computer from your
own disc image, a `.cue` file with its `.bin` file.

## Build from source

```bash
git clone --recursive <this repository>
python3 psxrecomp/psxrecomp_cli.py generate --config game.toml --project-root . --disc "path/to/your disc.cue"
python3 psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-release --exe-basename Tomb_Raider_III
```

It needs a C and C++ compiler, CMake, Ninja and Python 3.11 or newer. These commands are built and checked on macOS only.

Unofficial fan project. Tomb Raider III belongs to its owners. Licence: [LICENSE](LICENSE).
